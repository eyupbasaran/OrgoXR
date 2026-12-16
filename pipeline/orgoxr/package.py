"""Lesson packages on disk: manifest.json and lesson.bin (pipeline stage 13, ADR-06).

`write` lays each step's frame arrays out in lesson.bin, little-endian and
frame-major, each on a 4-byte boundary, so the client can view them as typed
arrays without copying. The same lesson always gives the same bytes.

`validate` checks a package against schema/lesson.schema.json and against
itself: the binary's length and hash, buffer views inside the file and shaped
for the lesson, finite values, indices in range, segments that cover the frames.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import jsonschema
import numpy as np

from . import definitions
from .lesson import Lesson

MANIFEST, BINARY = "manifest.json", "lesson.bin"
ALIGN = 4
DTYPES = {"i8": np.dtype("i1"), "f32": np.dtype("<f4"), "f16": np.dtype("<f2"), "u8": np.dtype("u1"), "u16": np.dtype("<u2"), "u32": np.dtype("<u4")}
WIDTH = 100  # manifest values whose JSON fits in this many characters stay on one line


@dataclass(frozen=True)
class Package:
    manifest: dict
    arrays: dict[str, dict[str, np.ndarray]]  # step id -> array name -> values


def write(lesson: Lesson, folder: str | Path) -> Path:
    """Write `lesson` into `folder`, created if needed."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    blob = bytearray()
    steps = []
    for step in lesson.manifest["steps"]:
        frames = dict(step["frames"])
        for name, array in lesson.arrays[step["id"]].items():
            blob += bytes(-len(blob) % ALIGN)
            frames[name] = {"offset": len(blob), "dtype": _dtype_name(array.dtype), "shape": list(array.shape)}
            blob += np.ascontiguousarray(array).tobytes()
        steps.append({**step, "frames": frames})
    manifest = {}
    for key, value in lesson.manifest.items():
        manifest[key] = steps if key == "steps" else value
        if key == "provenance":
            manifest["binary"] = {"uri": BINARY, "byte_length": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
    (folder / BINARY).write_bytes(bytes(blob))
    (folder / MANIFEST).write_text(pretty(manifest) + "\n", encoding="utf-8", newline="\n")
    return folder


def read(folder: str | Path) -> Package:
    """The manifest and every frame array of the package in `folder`. Validate it first."""
    folder = Path(folder)
    manifest = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
    blob = (folder / BINARY).read_bytes()
    arrays = {step["id"]: {name: array(blob, view) for name, view in step["frames"].items() if name != "count"}
              for step in manifest["steps"]}
    return Package(manifest, arrays)


def validate(folder: str | Path) -> list[str]:
    """Problems with the package in `folder`; an empty list means it is sound."""
    folder = Path(folder)
    try:
        manifest = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
        blob = (folder / BINARY).read_bytes()
    except (OSError, ValueError) as exc:
        return [str(exc)]
    errors = sorted(jsonschema.Draft202012Validator(definitions.schema("lesson")).iter_errors(manifest),
                    key=lambda e: list(e.absolute_path))
    if errors:
        return [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in errors]

    problems = []
    binary = manifest["binary"]
    if len(blob) != binary["byte_length"]:
        problems.append(f"{BINARY} has {len(blob)} bytes, but the manifest says {binary['byte_length']}")
    if hashlib.sha256(blob).hexdigest() != binary["sha256"]:
        problems.append(f"{BINARY} does not match the SHA-256 in the manifest")
    atoms = len(manifest["atoms"])
    if len({atom["map"] for atom in manifest["atoms"]}) != atoms:
        problems.append("atoms: map numbers repeat")
    ids = [inter["id"] for inter in manifest["intermediates"]]
    if len(set(ids)) != len(ids):
        problems.append("intermediates: ids repeat")
    for inter in manifest["intermediates"]:
        for field in ("formal_charges", "lone_pairs", "cip"):
            if len(inter[field]) != atoms:
                problems.append(f"intermediates/{inter['id']}/{field}: {len(inter[field])} values for {atoms} atoms")
    step_ids = [step["id"] for step in manifest["steps"]]
    if len(set(step_ids)) != len(step_ids):
        problems.append("steps: ids repeat")
    views: list[tuple[int, int, str]] = []
    for step in manifest["steps"]:
        problems += [f"steps/{step['id']}/{p}" for p in _check_step(step, atoms, set(ids), blob, views)]
    if "depiction_2d" in manifest:
        problems += [f"depiction_2d/{p}" for p in _check_depiction(manifest["depiction_2d"], atoms, set(ids), set(step_ids))]
    reach, last = 0, ""
    for start, stop, name in sorted(views):
        if start < reach:
            problems.append(f"buffer views {last} and {name} overlap")
        if stop > reach:
            reach, last = stop, name
    return problems


def _check_step(step: dict, atoms: int, intermediates: set[str], blob: bytes, views: list) -> list[str]:
    problems = [f"{end}: unknown intermediate {step[end]}" for end in ("from", "to") if step[end] not in intermediates]
    pairs = [tuple(bond["atoms"]) for bond in step["bonds"]]
    if bad := [list(p) for p in pairs if not p[0] < p[1] < atoms]:
        problems.append(f"bonds: {bad} are not pairs of atom indices, smaller first")
    if len(set(pairs)) != len(pairs):
        problems.append("bonds: a pair repeats")

    count = step["frames"]["count"]
    for name, view in step["frames"].items():
        if name == "count":
            continue
        shape, expected = view["shape"], _shape(name, count, atoms, len(pairs), view["shape"])
        size = int(np.prod(shape)) * DTYPES[view["dtype"]].itemsize
        if shape != expected:
            problems.append(f"frames/{name}: shape {shape}, expected {expected}")
        elif view["offset"] + size > len(blob):
            problems.append(f"frames/{name}: runs past the end of {BINARY}")
        else:
            views.append((view["offset"], view["offset"] + size, f"{step['id']}/{name}"))
            values = array(blob, view)
            if not np.isfinite(values).all():
                problems.append(f"frames/{name}: has values that are not finite")
            elif name == "t" and (values[0] != 0 or np.any(np.diff(values) <= 0)):
                problems.append("frames/t: does not start at 0 and increase")

    if step["ts_frame"] is not None and step["ts_frame"] >= count:
        problems.append(f"ts_frame {step['ts_frame']} is past the last frame, {count - 1}")
    following = 0
    for segment in step["segments"]:
        if segment["start"] != following or segment["end"] < segment["start"]:
            problems.append(f"segments: frames {segment['start']}-{segment['end']} do not follow on from frame {following - 1}")
        following = segment["end"] + 1
    if following != count:
        problems.append(f"segments: end on frame {following - 1}, but the last frame is {count - 1}")
    for number, arrow in enumerate(step["arrows"], 1):
        for end in ("from", "to"):
            (kind, value), = arrow[end].items()
            if any(atom >= atoms for atom in (value if kind == "bond" else [value])):
                problems.append(f"arrows/{number}/{end}: atom index out of range")
            elif kind == "bond" and tuple(sorted(value)) not in pairs:
                problems.append(f"arrows/{number}/{end}: {value} is not one of the step's bonds")
        if arrow["anchor_bond"] >= len(pairs):
            problems.append(f"arrows/{number}: anchor_bond {arrow['anchor_bond']} is out of range")
        if "bulge" in arrow:
            frame = arrow["bulge"]["frame_atoms"]
            if len(set(frame)) != 3 or max(frame) >= atoms:
                problems.append(f"arrows/{number}/bulge: frame_atoms {frame} are not three different atoms")
            if abs(np.linalg.norm(arrow["bulge"]["direction"]) - 1) > 1e-3:
                problems.append(f"arrows/{number}/bulge: the direction does not have unit length")
    if len(step["focus"]) != atoms:
        problems.append(f"focus: {len(step['focus'])} values for {atoms} atoms")
    if "view" in step and abs(np.linalg.norm(step["view"]["quaternion"]) - 1) > 1e-3:
        problems.append("view: the quaternion does not have unit length")
    if late := [note["frame"] for note in step.get("annotations", []) if note["frame"] >= count]:
        problems.append(f"annotations: frames {late} are past the last frame")
    return problems


def _check_depiction(depiction: dict, atoms: int, intermediates: set[str], steps: set[str]) -> list[str]:
    problems = []
    for field, known in (("coords", intermediates), ("stereo", intermediates), ("base_svg", steps)):
        if unknown := sorted(set(depiction[field]) - known):
            problems.append(f"{field}: unknown ids {unknown}")
    for key, coords in depiction["coords"].items():
        if len(coords) != atoms:
            problems.append(f"coords/{key}: {len(coords)} entries for {atoms} atoms")
    for key, hints in depiction["stereo"].items():
        if bad := [hint["atoms"] for hint in hints if max(hint["atoms"]) >= atoms or hint["atoms"][0] == hint["atoms"][1]]:
            problems.append(f"stereo/{key}: {bad} are not pairs of atom indices")
    return problems


def _shape(name: str, frames: int, atoms: int, bonds: int, shape: list[int]) -> list[int]:
    """The shape a step's frame array must have; `ao` may hold any number of representations."""
    return {"positions": [frames, atoms, 3], "energy": [frames], "s": [frames], "t": [frames],
            "bond_orders": [frames, bonds], "charges": [frames, atoms], "ao": [shape[0], frames, atoms, 4]}[name]


def array(blob: bytes, view: dict) -> np.ndarray:
    count = int(np.prod(view["shape"]))
    return np.frombuffer(blob, DTYPES[view["dtype"]], count, view["offset"]).reshape(view["shape"])


def _dtype_name(dtype) -> str:
    for name, known in DTYPES.items():
        if np.dtype(dtype) == known:
            return name
    raise ValueError(f"lesson.bin has no buffer type for {dtype}")


def pretty(value, indent: str = "") -> str:
    """JSON that keeps lists of numbers or strings, and anything short, on one line, so diffs stay readable."""
    flat = json.dumps(value, ensure_ascii=False)
    scalars = isinstance(value, list) and not any(isinstance(v, (dict, list)) for v in value)
    if not isinstance(value, (dict, list)) or scalars or len(indent) + len(flat) <= WIDTH:
        return flat
    inner = indent + "  "
    if isinstance(value, dict):
        lines = [f"{inner}{json.dumps(key, ensure_ascii=False)}: {pretty(item, inner)}" for key, item in value.items()]
        return "{\n" + ",\n".join(lines) + f"\n{indent}}}"
    return "[\n" + ",\n".join(inner + pretty(item, inner) for item in value) + f"\n{indent}]"
