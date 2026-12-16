"""A lesson's content, from its reaction definition and the computed frames of each
step: the manifest entries and the frame arrays that `package` writes to disk.

The manifest follows schema/lesson.schema.json. Atoms are rows in map-number
order, the same in every step. The time map, the default view and the shape of
the arrows are worked out here, from the frames, and so is the 2D depiction,
from the definition, and the exercises' answer keys (`orgoxr.exercises`). What is
not computed yet stays out of the lesson: ambient occlusion and density.

A stereochemistry lesson's static steps are its isomers, already laid out in the
view frame (`orgoxr.stereo`); the manifest's `stereo` says how they relate, from
the definition alone (`relations`).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from rdkit import Chem
from scipy.spatial.transform import Rotation

from . import __version__, definitions, depiction, exercises, structures
from .analysis import arrows
from .animation import curves, timing, view

SCHEMA = "orgoxr.lesson/1.0.0-draft.2"
METHOD = "GFN2-xTB"  # as in orgoxr.xtb, which needs tblite; packaging does not
EV_KCAL = 23.060548  # kcal/mol per eV
KINDS = ("approach", "path", "departure", "hold")  # segment kinds, as numbered in StepFrames.segments


@dataclass(frozen=True)
class StepFrames:
    """One step's frames as the pipeline computed them, with atoms in map-number order."""

    maps: np.ndarray  # (atoms,) map number of each row
    positions: np.ndarray  # (frames, atoms, 3), Å
    energies: np.ndarray | None  # (frames,), eV; None in a summary step, whose motion is drawn and not computed
    bond_orders: np.ndarray  # (frames, atoms, atoms), Wiberg; in a summary step Lewis orders, blended
    charges: np.ndarray  # (frames, atoms), e; in a summary step formal charges, blended
    s: np.ndarray  # (frames,), reaction coordinate
    ts_frame: int | None
    interpolated: np.ndarray  # (frames,), True where geodesic rather than computed
    segments: np.ndarray | None = None  # (frames,), an index into KINDS; None when every frame is path

    @classmethod
    def load(cls, path: str | Path) -> StepFrames:
        """Frames as the B1.1, B2.1 and stage 7 scripts write them (frames.npz)."""
        data = np.load(Path(path).expanduser())
        return cls(maps=data["maps"], positions=data["positions"],
                   energies=data["energies_eV"] if "energies_eV" in data.files else None,
                   bond_orders=data["bond_orders"], charges=data["charges"], s=data["s"],
                   ts_frame=int(data["ts_frame"]), interpolated=data["interpolated"],
                   segments=data["segments"] if "segments" in data.files else None)


@dataclass(frozen=True)
class Lesson:
    """The manifest without `binary`, with only the frame count in each step's `frames`,
    and the arrays for lesson.bin: step id -> array name -> values in their stored type."""

    manifest: dict
    arrays: dict[str, dict[str, np.ndarray]]


def assemble(path: str | Path, frames: dict[str, StepFrames]) -> Lesson:
    """The lesson of the definition at `path`, given the frames of each of its steps."""
    defn = definitions.load(path)
    if missing := [step.id for step in defn.steps if step.id not in frames]:
        raise ValueError(f"no frames for step {', '.join(missing)}")
    if unknown := sorted(set(frames) - {step.id for step in defn.steps}):
        raise ValueError(f"the definition has no step {', '.join(unknown)}")
    order = definitions.atom_order(defn)
    maps = [number for number, _ in order]
    numbered = {key: definitions.numbered(defn, key) for key in defn.intermediates}
    # energies are relative to the first frame of the lesson that has one (a summary step has none)
    reference = next((float(frames[step.id].energies[0]) for step in defn.steps if frames[step.id].energies is not None), 0.0)
    numbers = [Chem.GetPeriodicTable().GetAtomicNumber(element) for _, element in order]
    steps, arrays = [], {}
    for step in defn.steps:
        # a summary step after another keeps its view: the client shows the whole lesson from the first step's
        seen = steps[-1]["view"]["quaternion"] if steps and step.kind == "summary" else None
        entry, arrays[step.id] = _step(step, frames[step.id], maps, numbered, reference, numbers, seen)
        steps.append(entry)
    drawing = depiction.depict(defn)
    still = {"stereo": _stereo(defn, frames, maps)} if all(step.kind == "static" for step in defn.steps) else {}
    keys = exercises.keys(defn, arrays, maps, steps)
    manifest = {
        "schema": SCHEMA,
        "id": defn.id,
        "title": defn.title,
        "module": defn.module,
        "provenance": {
            "compiler": f"orgoxr {__version__}",
            "method": f"{METHOD}/ALPB({defn.solvent})" if defn.solvent else METHOD,
            "solvent": defn.solvent,
            "definition_sha256": definitions.sha256(path),
            "qualitative_energies": True,
        },
        "atoms": [{"element": element, "map": number} for number, element in order],
        "intermediates": [_intermediate(inter, numbered[key], maps) for key, inter in defn.intermediates.items()],
        "steps": steps,
        "depiction_2d": {"size": drawing.size, "coords": {key: drawing.coords for key in defn.intermediates},
                         "stereo": drawing.stereo, "base_svg": drawing.base_svg},
        **still,
        **({"exercises": keys} if keys else {}),
    }
    return Lesson(manifest, arrays)


def _stereo(defn: definitions.ReactionDefinition, frames: dict[str, StepFrames], maps: list[int]) -> dict:
    """How the isomers of a stereochemistry lesson relate; their double bonds' E/Z; and the mirror planes,
    x = constant in the view frame, between an isomer and the one before it that it mirrors."""
    keys = [step.source for step in defn.steps]
    pairs, chiral = relations(defn, keys)
    row = {number: i for i, number in enumerate(maps)}
    double = {key: [{"atoms": [row[a], row[b]], "label": label}
                    for (a, b), label in sorted(structures.bond_labels(defn.intermediates[key].mol).items())]
              for key in keys}
    mirrors = []
    for before, after in zip(defn.steps, defn.steps[1:]):
        a, b = frames[before.id].positions[0].astype(float), frames[after.id].positions[0].astype(float)
        plane = float(np.mean(a[:, 0] + b[:, 0]) / 2)
        if np.abs(b - a * [-1.0, 1.0, 1.0] - [2 * plane, 0.0, 0.0]).max() < 1e-3:
            mirrors.append({"between": [before.source, after.source], "x": round(plane, 4) + 0.0})
    return {"relations": pairs, "chiral": chiral, "double_bonds": {key: found for key, found in double.items() if found},
            "mirrors": mirrors}


def relations(defn: definitions.ReactionDefinition, keys: list[str]) -> tuple[list[dict], dict[str, bool]]:
    """How each pair of the isomers `keys` relate (enantiomers when one is the other's mirror image,
    otherwise diastereomers), and whether each is chiral: an isomer with stereocentres that is its own
    mirror image is meso."""
    own = {key: structures.canonical(defn.intermediates[key].mol) for key in keys}
    mirror = {key: structures.canonical(defn.intermediates[key].mol, mirror=True) for key in keys}
    pairs = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            kind = "identical" if own[a] == own[b] else "enantiomers" if mirror[a] == own[b] else "diastereomers"
            pairs.append({"between": [a, b], "relation": kind})
    return pairs, {key: own[key] != mirror[key] for key in keys}


def _intermediate(inter: definitions.Intermediate, mol, maps: list[int]) -> dict:
    charges, pairs, cip = structures.formal_charges(mol), structures.lone_pairs(mol), structures.cip_labels(inter.mol)
    return {"id": inter.id, "smiles": inter.smiles, "name": inter.name,
            "formal_charges": [charges[n] for n in maps], "lone_pairs": [pairs[n] for n in maps],
            "cip": [cip.get(n) for n in maps]}


def _step(step: definitions.Step, frames: StepFrames, maps: list[int], numbered: dict, reference: float,
          numbers: list[int], seen: list[float] | None = None) -> tuple[dict, dict]:
    _check(step, frames, maps)
    count, atoms = frames.positions.shape[:2]
    row = {number: i for i, number in enumerate(maps)}

    # The bonds are those of the two intermediates. Wiberg orders above 0.1 also appear
    # between atoms that never bond (O···Br reaches 0.12 at the SN2 TS); those stay out.
    start, end = (structures.bond_orders(numbered[key]) for key in (step.source, step.target))
    pairs = sorted(tuple(sorted(row[n] for n in pair)) for pair in start.keys() | end.keys())
    lewis = [(start.get(frozenset((maps[i], maps[j])), 0), end.get(frozenset((maps[i], maps[j])), 0)) for i, j in pairs]
    roles = [arrows.role(a, b, frames.bond_orders[:, i, j]) for (i, j), (a, b) in zip(pairs, lewis)]

    sites, anchors = [], []
    for number, arrow in enumerate(step.arrows, 1):
        sites.append({"from": _site(arrow["from"], row), "to": _site(arrow["to"], row)})
        try:
            anchors.append(arrows.anchor(sites[-1], pairs, roles))
        except arrows.ArrowError as exc:
            raise ValueError(f"step {step.id}, arrow {number}: {exc}") from None

    turning = [row[n] for n in step.dihedral]  # a conformation step: the dihedral it turns
    ring = _ring(numbered[step.source], turning, row) if turning else []
    centres = ([row[n] for n in structures.cip_labels(numbered[step.source])]
               + [row[n] for pair in structures.bond_labels(numbered[step.source]) for n in pair]
               if step.kind == "static" else [])  # an isomer: its stereocentres and stereogenic double bonds
    focus = _focus(atoms, pairs, roles, ring or turning or centres)
    orders = np.stack([frames.bond_orders[:, i, j] for i, j in pairs], axis=1)
    changing = [k for k, r in enumerate(roles) if r != "spectator"]
    core = [k for k, weight in enumerate(focus) if weight > 0] or list(range(atoms))
    left = _atoms(sites[0]["from"]) if sites else []  # the first arrow starts at the incoming group
    plane = [row[n] for n in step.anti_periplanar]  # E2: the H–C–C–Br plane faces the viewer at the TS
    joined = structures.cycloaddition(numbered[step.source], step.forming)  # Diels–Alder: the diene below
    stack = None
    if joined:
        smaller = next(m for m in structures.fragments(numbered[step.source]) if joined[0][1] in m)
        stack = ([row[a] for a, _ in joined], [row[b] for _, b in joined], sorted(row[n] for n in smaller))
    bridge = structures.bridging(numbered[step.source], step.forming)  # Br₂ on an alkene: the double bond in front
    if step.kind == "static":
        quaternion = np.array([0.0, 0.0, 0.0, 1.0])  # the isomers are laid out in the view frame already
    elif seen is not None:
        quaternion = np.array(seen)
    elif bridge:
        atom, ends = bridge
        own = next(m for m in structures.fragments(numbered[step.source]) if ends[0] in m)
        quaternion = view.bridged(frames.positions, tuple(row[n] for n in ends), row[atom], sorted(row[n] for n in own - set(ends)))
    elif turning:
        quaternion = (view.chair(frames.positions, ring, *_substituted(numbered[step.source], ring, row)) if ring
                      else view.newman(frames.positions, turning))
    else:
        quaternion = view.default_view(frames.positions, core, left, plane, frames.ts_frame or 0, stack)
    arrow_entries = _arrows(sites, anchors, frames, pairs, roles, core, quaternion, numbers)
    kinds = frames.segments if frames.segments is not None else np.full(count, KINDS.index("path"))
    path = np.flatnonzero(kinds == KINDS.index("path"))
    paced = (int(path[0]), int(path[-1])) if 0 < len(path) < count else None
    entry = {
        "id": step.id,
        "from": step.source,
        "to": step.target,
        "kind": step.kind,
        "qualitative": step.kind != "irc",
        "ts_frame": frames.ts_frame,
        "frames": {"count": count},
        "segments": _segments(kinds, frames.interpolated),
        "bonds": [{"atoms": [i, j], "role": r, "order_start": a, "order_end": b}
                  for (i, j), r, (a, b) in zip(pairs, roles, lewis)],
        "arrows": arrow_entries,
        "focus": focus,
        **({"dihedral": turning} if turning else {}),
        # the pivot is the reactive centre, which B1.1 pins at the origin
        "view": {"quaternion": _rounded(quaternion, 6), "pivot": [0.0, 0.0, 0.0]},
    }
    data = {
        "positions": frames.positions.astype("<f4"),
        **({"energy": ((frames.energies - reference) * EV_KCAL).astype("<f4")} if frames.energies is not None else {}),
        "s": frames.s.astype("<f4"),
        "t": (np.zeros(1) if count == 1
              else timing.time_map(orders[:, changing], frames=frames.positions.astype(float), path=paced,
                                   glide=step.kind == "summary")).astype("<f4"),
        "bond_orders": orders.astype("<f2"),
        "charges": frames.charges.astype("<f2"),
    }
    return entry, data


def _arrows(sites: list[dict], anchors: list[int], frames: StepFrames, pairs: list[tuple[int, int]],
            roles: list[str], core: list[int], quaternion, numbers: list[int]) -> list[dict]:
    """Arrow entries with their shape: the bulge, chosen at the TS and stored in a frame of three
    atoms (04-animation §5)."""
    here = frames.positions[frames.ts_frame if frames.ts_frame is not None else len(frames.positions) // 2].astype(float)
    neighbours = {k: set() for k in range(len(numbers))}
    for i, j in pairs:
        neighbours[i].add(j)
        neighbours[j].add(i)
    viewer = Rotation.from_quat(quaternion).inv().apply([0.0, 0.0, 1.0])  # from the molecule towards the camera
    ring = _cyclic(pairs, roles)  # a cyclic step (Diels–Alder): every arrow bulges out of the ring
    entries = []
    for number, (site, anchor) in enumerate(zip(sites, anchors), 1):
        pair = pairs[anchor]
        bulge = (curves.bulge(here, numbers, site, pair, ring, viewer, curves.OUTWARD) if ring
                 else curves.bulge(here, numbers, site, pair, core, viewer))
        frame = curves.frame_atoms(frames.positions, pair, neighbours, numbers)
        entries.append({**site, "anchor_bond": anchor,
                        "bulge": {"frame_atoms": frame, "direction": _rounded(curves.axes(here, frame) @ bulge)},
                        "group": 0, "number": number})
    return entries


def _cyclic(pairs: list[tuple[int, int]], roles: list[str]) -> list[int]:
    """The atoms of the step's changing bonds when those bonds close one ring, each atom in two of them
    (Diels–Alder: the six atoms of the new ring; a four-centre addition: four); otherwise none."""
    changing = [pair for pair, r in zip(pairs, roles) if r != "spectator"]
    counts = Counter(atom for pair in changing for atom in pair)
    if not changing or any(count != 2 for count in counts.values()):
        return []
    seen, todo = {changing[0][0]}, [changing[0][0]]
    while todo:
        atom = todo.pop()
        for pair in changing:
            if atom in pair and (other := pair[0] if pair[1] == atom else pair[1]) not in seen:
                seen.add(other)
                todo.append(other)
    return sorted(counts) if len(seen) == len(counts) else []


def _rounded(vector, digits: int = 4) -> list[float]:
    return [round(float(v), digits) + 0.0 for v in vector]  # + 0.0 turns -0.0 into 0.0


def _check(step: definitions.Step, frames: StepFrames, maps: list[int]) -> None:
    if [int(n) for n in frames.maps] != maps:
        raise ValueError(f"step {step.id}: the frames were computed for another atom order")
    count, atoms = frames.positions.shape[:2]
    shapes = {"positions": (count, atoms, 3), "energies": (count,), "bond_orders": (count, atoms, atoms),
              "charges": (count, atoms), "s": (count,), "interpolated": (count,), "segments": (count,)}
    if wrong := [name for name, shape in shapes.items()
                 if getattr(frames, name) is not None and getattr(frames, name).shape != shape]:
        raise ValueError(f"step {step.id}: frame arrays of the wrong shape: {', '.join(wrong)}")
    if frames.ts_frame is not None and not 0 <= frames.ts_frame < count:
        raise ValueError(f"step {step.id}: TS frame {frames.ts_frame} is outside the {count} frames")


def _site(site: dict, row: dict[int, int]) -> dict:
    """An electron site of the definition (map numbers) as rows."""
    (kind, value), = site.items()
    return {kind: sorted(row[n] for n in value) if kind == "bond" else row[value]}


def _atoms(site: dict) -> list[int]:
    (kind, value), = site.items()
    return list(value) if kind == "bond" else [value]


def _segments(kinds: np.ndarray, interpolated: np.ndarray) -> list[dict]:
    """Runs of frames of one kind, computed or interpolated."""
    flags = np.asarray(interpolated, dtype=bool)
    starts = [0] + [k for k in range(1, len(flags)) if flags[k] != flags[k - 1] or kinds[k] != kinds[k - 1]]
    ends = starts[1:] + [len(flags)]
    return [{"kind": KINDS[int(kinds[a])], "start": a, "end": b - 1, "interpolated": bool(flags[a])}
            for a, b in zip(starts, ends)]


def _ring(mol, turning: list[int], row: dict[int, int]) -> list[int]:
    """The rows of the smallest ring of `mol` that holds the turning dihedral's bond b–c, if any."""
    rings = [sorted(row[mol.GetAtomWithIdx(k).GetAtomMapNum()] for k in ring) for ring in mol.GetRingInfo().AtomRings()]
    holding = [ring for ring in rings if {turning[1], turning[2]} <= set(ring)]
    return min(holding, key=len) if holding else []


def _substituted(mol, ring: list[int], row: dict[int, int]) -> tuple[int, int | None]:
    """The ring atom with the most heavy atoms bonded to it outside the ring (methylcyclohexane's C1),
    and the first of those, if any."""
    outside = {row[atom.GetAtomMapNum()]: sorted(row[other.GetAtomMapNum()] for other in atom.GetNeighbors()
                                                 if other.GetAtomicNum() > 1 and row[other.GetAtomMapNum()] not in ring)
               for atom in mol.GetAtoms() if row[atom.GetAtomMapNum()] in ring}
    anchor = max(ring, key=lambda k: (len(outside[k]), -k))
    return anchor, (outside[anchor] or [None])[0]


def _focus(atoms: int, pairs: list[tuple[int, int]], roles: list[str], turning: list[int] | None = None) -> list[float]:
    """1 for atoms in a bond that changes, 0.5 for the atoms bonded to them, 0 for the rest. In a
    conformation step, the turning dihedral's atoms, or the ring it lies in, count as changing."""
    reacting = {atom for pair, r in zip(pairs, roles) if r != "spectator" for atom in pair} | set(turning or [])
    near = {b for i, j in pairs for a, b in ((i, j), (j, i)) if a in reacting}
    return [1.0 if k in reacting else 0.5 if k in near else 0.0 for k in range(atoms)]
