"""Electron density along a lesson (objective O4, ADR-05), for the client to draw over the molecule.

`orgoxr density FILE --package FOLDER` adds `density.json` and `density.bin` to a built lesson package. It is a
step of its own, after `orgoxr build`: the build stays fast and byte for byte reproducible, and density is
computed only for the lessons that show it (SN2 and Diels–Alder, O4). At keyframes along each step, a PySCF
single point on the frame's geometry gives the molecule's orbitals: B3LYP/def2-SVP with density fitting, one
thread, in the lesson's solvent as a polarizable continuum (PCM) or in the gas phase; an SCF that DIIS does not
converge is finished second order. `--cache FOLDER` keeps the orbitals, so the fields can be made again
without repeating the single points.

**Three fields**, the three views of proposal §2.1:

- **total**: the valence density, every occupied orbital but the cores, as a sequence of Gaussian splats that the
  client draws as a cloud (`orgoxr.splats`: anisotropic, non-negative weights, the same splats all along a step);
- **deformation**: Δρ = ρ − Σ ρ_atom, against spherical free atoms at the same level (B3LYP, fractional
  occupations: PySCF's `atom_ks`). Positive in bonds and lone pairs, negative where the free atoms had density that
  the molecule moved elsewhere;
- **change**: ρ − ρ_start, what has changed since the step's first frame, in a frame that moves with the atoms.
  On a fixed grid the difference of two frames mostly shows atoms moving. So the first frame's density is
  shared out among the atoms by Hirshfeld's weights w_A = ρ_A / Σ ρ_B, and each atom's share travels and turns with the
  atom (after Lander et al., Mol. Phys. 2023, who shift the shares; here they turn as well, with the bonds that
  last the step, or a spinning methyl group would show as a change). The free atoms' own densities are
  spherical and travel with them, so they cancel, and the difference is Δρ − Σ_A (w_A Δρ_start, carried along).

**What is stored.** density.json has the keyframes, the checks and where each array lies in density.bin. There, the
splats are 32-bit floats, and each signed field is its two isosurfaces, at ± its isovalue, as triangle meshes
(`orgoxr.surfaces`): two colours of cloud do not blend in any order, as one does (docs/build/03-visual-design.md §7).
A mesh vertex has its place in the cube around the keyframe's atoms, its normal, and the two atoms nearest it with
the nearer one's weight, by which the client moves it between keyframes.

**Checks**, per keyframe: for each signed field the electrons it moves (the integral of its positive part), its
whole integral (on a grid of `POINTS`³, which is finite and coarse near the nuclei), and how far the drawn
meshes lie from the field's own surface; for the splats, those of `splats.check`. docs/build/density-fidelity.md has them.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np

from . import definitions, package, surfaces

SCHEMA = "orgoxr.density/0.2.0"
DATA, BINARY = "density.json", "density.bin"
MESH = ("places", "normals", "atoms", "indices")  # a signed field's arrays
XC, BASIS = "b3lyp", "def2-svp"
BOHR = 0.529177210903  # Å
KEYFRAMES = 20  # along a step's path segment, besides its TS and the step's first and last frames
POINTS = 72  # grid points along each edge of a keyframe's cube: about 0.15 Å apart
MARGIN = 2.4  # Å of grid beyond the outermost atoms
# e/Å³: the ± isosurfaces the client draws. Deformation: 0.05 showed every C–H bond and hid the reaction
ISOVALUES = {"deformation": 0.1, "change": 0.05}
BALL = 0.3  # the client's ball radius, × the van der Waals radius: what lies inside a ball is not seen
VAN_DER_WAALS = {"H": 1.2, "C": 1.7, "N": 1.55, "O": 1.52, "B": 1.92, "Cl": 1.75, "Br": 1.85, "S": 1.8}
PERMITTIVITY = {"water": 78.36, "methanol": 32.61, "ethanol": 24.85, "ch2cl2": 8.93, "thf": 7.43,
                "toluene": 2.37, "acetone": 20.49}
# the orbitals that are no part of the valence density: 1s; to 2p for S and Cl; to 3d for Br
CORE = {"H": 0, "B": 1, "C": 1, "N": 1, "O": 1, "S": 5, "Cl": 5, "Br": 14}
AROUND = 0.3  # Å: how far round a bond its electrons are counted (`regions`)
REACH = 6.0  # Å from an atom beyond which its share of the first frame's density is not looked for
STIFFNESS = 1e-3  # holds an atom's turn still where its neighbours do not settle it (a lone ion, a twist about one bond)


def level(solvent: str | None) -> str:
    """The single points' method, in words."""
    import pyscf

    medium = f"PCM({solvent})" if solvent else "gas phase"
    return f"B3LYP/def2-SVP, PySCF {pyscf.__version__}, density fitting, {medium}"


@dataclass(frozen=True)
class Solution:
    """One keyframe's single point: its atoms at `positions` (Å), and its orbitals, per spin."""
    elements: tuple[str, ...]
    positions: np.ndarray
    charge: int
    coefficients: tuple[np.ndarray, ...]  # per spin (one for a closed shell): the occupied orbitals, by column
    occupation: float  # electrons in each orbital: 2 for a closed shell, 1 per spin otherwise

    @cached_property
    def mol(self):
        from pyscf import gto

        electrons = sum(gto.charge(element) for element in self.elements) - self.charge
        return gto.M(atom=[(e, tuple(p)) for e, p in zip(self.elements, self.positions)], basis=BASIS,
                     charge=self.charge, spin=electrons % 2, unit="Angstrom", verbose=0)

    @property
    def core(self) -> int:
        return sum(CORE[element] for element in self.elements)

    @property
    def valence_electrons(self) -> float:
        return sum(self.occupation * (c.shape[1] - self.core) for c in self.coefficients)

    @cached_property
    def free(self) -> list[np.ndarray]:
        """The spherical free atoms' density matrices, one per atom, in its own basis functions."""
        from pyscf.scf import atom_ks

        found = atom_ks.get_atm_nrks(self.mol, xc=XC)
        blocks = []
        for i in range(self.mol.natm):
            symbol = self.mol.atom_symbol(i)
            _, _, c, occupations = found[symbol if symbol in found else self.mol.atom_pure_symbol(i)]
            blocks.append((c * occupations) @ c.T)
        return blocks

    def _matrix(self, skip: int = 0) -> np.ndarray:
        return sum(self.occupation * c[:, skip:] @ c[:, skip:].T for c in self.coefficients)

    def _evaluate(self, points: np.ndarray, matrix: np.ndarray) -> np.ndarray:
        from pyscf.dft import numint

        values = np.empty(len(points))
        for ao, at in self._orbitals(points):
            values[at] = numint.eval_rho(self.mol, ao, matrix)
        return values / BOHR ** 3

    def _orbitals(self, points: np.ndarray, size: int = 20000):
        from pyscf.dft import numint

        for start in range(0, len(points), size):  # in chunks, to keep the orbitals' values small
            yield numint.eval_ao(self.mol, points[start:start + size] / BOHR), slice(start, start + size)

    def valence(self, points: np.ndarray) -> np.ndarray:
        """The valence density at `points` (Å), in electrons per Å³."""
        return self._evaluate(points, self._matrix(self.core))

    def deformation(self, points: np.ndarray) -> np.ndarray:
        """Δρ = ρ − Σ ρ_atom at `points` (Å), in electrons per Å³."""
        import scipy.linalg

        return self._evaluate(points, self._matrix() - scipy.linalg.block_diag(*self.free))

    def weights(self, points: np.ndarray) -> np.ndarray:
        """Hirshfeld's weights ρ_A / Σ ρ_B of the free atoms at `points`: [atoms, points], 0 where there is no density."""
        slices = self.mol.aoslice_by_atom()[:, 2:]
        found = np.zeros((self.mol.natm, len(points)))
        for ao, at in self._orbitals(points):
            atoms = np.array([np.einsum("gi,ij,gj->g", ao[:, a:b], block, ao[:, a:b], optimize=True)
                              for (a, b), block in zip(slices, self.free)])
            total = atoms.sum(0)
            found[:, at] = np.divide(atoms, total, out=np.zeros_like(atoms), where=total > 1e-12)
        return found

    def share(self, atom: int, points: np.ndarray) -> np.ndarray:
        """w_A Δρ at `points`: the part of the deformation density that Hirshfeld's weights give to `atom`."""
        return self.weights(points)[atom] * self.deformation(points)


def solve(elements, positions: np.ndarray, charge: int, spin: int, solvent: str | None = None) -> Solution:
    """The single point of atoms at `positions` (Å), in `solvent` (PCM) or the gas phase."""
    from pyscf import dft, gto, lib

    lib.num_threads(1)
    mol = gto.M(atom=[(e, tuple(p)) for e, p in zip(elements, positions)], basis=BASIS, charge=charge, spin=spin,
                unit="Angstrom", verbose=0)
    mf = (dft.RKS(mol) if spin == 0 else dft.UKS(mol)).density_fit()
    mf.xc = XC
    mf.grids.level = 2
    mf.conv_tol = 1e-9
    mf.max_cycle = 150
    if solvent:
        mf = mf.PCM()
        mf.with_solvent.eps = PERMITTIVITY[solvent]
    mf.kernel()
    if not mf.converged:  # second order, from where DIIS stopped
        mf = mf.newton()
        mf.kernel(mf.make_rdm1())
    if not mf.converged:
        raise RuntimeError("the single point did not converge")
    spins = [(mf.mo_coeff, mf.mo_occ)] if spin == 0 else list(zip(mf.mo_coeff, mf.mo_occ))
    return Solution(tuple(elements), np.asarray(positions, float), charge,
                    tuple(c[:, occupied > 0] for c, occupied in spins), 2.0 if spin == 0 else 1.0)


def cached(folder: Path | None, name: str, elements, positions: np.ndarray, charge: int, spin: int,
           solvent: str | None) -> Solution:
    """`solve`, kept in `folder` as `name`.npz and read back while the level and the atoms are the same."""
    path = folder / f"{name}.npz" if folder else None
    if path and path.exists():
        with np.load(path) as stored:
            if str(stored["level"]) == level(solvent) and np.array_equal(stored["positions"], positions):
                return Solution(tuple(elements), np.asarray(positions, float), charge,
                                tuple(stored["coefficients"]), float(stored["occupation"]))
    solution = solve(elements, positions, charge, spin, solvent)
    if path:
        folder.mkdir(parents=True, exist_ok=True)
        np.savez(path, level=level(solvent), positions=positions, coefficients=np.array(solution.coefficients),
                 occupation=solution.occupation)
    return solution


def turns(start: np.ndarray, now: np.ndarray, bonds: list[tuple[int, int]]) -> np.ndarray:
    """How each atom's surroundings have turned between two frames: a rotation matrix per atom, the best fit
    of the atoms within two of the `bonds` (those that last the step), nearer ones counting for more. `STIFFNESS`
    pulls towards no turn, which settles what the neighbours leave open."""
    near = [set() for _ in start]
    for a, b in bonds:
        near[a].add(b)
        near[b].add(a)
    found = np.empty((len(start), 3, 3))
    for i, first in enumerate(near):
        around = sorted((first | {k for j in first for k in near[j]}) - {i})
        before, after = start[around] - start[i], now[around] - now[i]
        weights = 1 / np.maximum((before ** 2).sum(1), 1e-6)
        u, _, vt = np.linalg.svd((after * weights[:, None]).T @ before + STIFFNESS * np.eye(3))
        found[i] = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
    return found


def carried(start: Solution, positions: np.ndarray, bonds: list[tuple[int, int]], points: np.ndarray) -> np.ndarray:
    """The first frame's deformation density with each atom's share moved and turned to where the atom is now."""
    values = np.zeros(len(points))
    for i, turn in enumerate(turns(start.positions, positions, bonds)):
        offset = points - positions[i]
        here = (offset ** 2).sum(1) < REACH ** 2
        values[here] += start.share(i, offset[here] @ turn + start.positions[i])
    return values


def cube(positions: np.ndarray) -> tuple[np.ndarray, float]:
    """The corner (lowest x, y, z) and the spacing (Å) of the cubic grid around atoms at `positions`."""
    low, high = positions.min(0) - MARGIN, positions.max(0) + MARGIN
    edge = float((high - low).max())
    centre = (low + high) / 2
    return centre - edge / 2, edge / (POINTS - 1)


def points_of(corner: np.ndarray, spacing: float) -> np.ndarray:
    """The grid points, [x, y, z] in turn, z fastest."""
    axis = np.arange(POINTS) * spacing
    return np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1).reshape(-1, 3) + corner


def keyframes(step: dict) -> list[int]:
    """The frames density is computed at: KEYFRAMES along the path segment, the TS, and the step's first and last."""
    count = step["frames"]["count"]
    path = next((s for s in step["segments"] if s["kind"] == "path"), {"start": 0, "end": count - 1})
    along = np.linspace(path["start"], path["end"], KEYFRAMES).round().astype(int).tolist()
    ts = step["ts_frame"]
    if ts is not None:  # in the place of any keyframe next to it
        along = [k for k in along if abs(k - ts) > 2] + [ts]
    return sorted({0, count - 1, path["start"], path["end"], *along})


def meshes(field, values: np.ndarray, corner: np.ndarray, spacing: float, level: float, elements,
           positions: np.ndarray) -> tuple[list[surfaces.Mesh], list[float]]:
    """The + and − `level` surfaces of a field, from its `values` on the grid, without the pieces that lie inside the atoms'
    balls, and how far they are from the field's own: the mean and the 95th percentile (Å)."""
    found, off = [], []
    for sign in (1, -1):
        one = surfaces.surface(lambda at: sign * field(at), sign * values.reshape(POINTS, POINTS, POINTS), corner, spacing, level)
        one = surfaces.without(one, balls(elements, positions, one.vertices))
        found.append(one)
        if len(one.triangles):
            off.append((len(one.triangles), *surfaces.distance(lambda at: sign * field(at), one, level)))
    if not off:
        return found, [0.0, 0.0]
    count, mean, most = np.array(off).T
    return found, [round(float(np.average(mean, weights=count)), 4), round(float(most.max()), 4)]


def quantized(mesh: surfaces.Mesh, corner: np.ndarray, edge: float, atoms: np.ndarray) -> dict[str, np.ndarray]:
    """A mesh as density.bin keeps it: `places`, each vertex's x, y and z in the cube, and the nearer of its two nearest atoms'
    weight (0.5 to 1, by distance), as 16-bit shares of one; `normals`, as signed bytes, with a spare; `atoms`, the two
    atoms, with two spares; and `indices`, the triangles."""
    apart = np.linalg.norm(mesh.vertices[:, None] - atoms[None], axis=-1)
    near = np.argsort(apart, axis=1, kind="stable")[:, :2]
    one, other = np.take_along_axis(apart, near, 1).T
    places = np.column_stack([(mesh.vertices - corner) / edge, other / np.maximum(one + other, 1e-9)])
    normals = np.column_stack([mesh.normals, np.zeros(len(mesh.normals))])
    return {"places": np.round(np.clip(places, 0, 1) * 65535).astype(np.uint16),
            "normals": np.round(normals * 127).astype(np.int8),
            "atoms": np.column_stack([near, np.zeros_like(near)]).astype(np.uint8), "indices": mesh.triangles.astype(np.uint16)}


def balls(elements, positions: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Which `points` lie inside the balls the client draws for the atoms."""
    inside = np.zeros(len(points), bool)
    for element, position in zip(elements, positions):
        inside |= ((points - position) ** 2).sum(1) < (BALL * VAN_DER_WAALS[element]) ** 2
    return inside


def joined(parts: list[dict[str, np.ndarray]], put) -> dict:
    """A field's meshes, one after another in four arrays, each written by `put`; and in `parts`, for each keyframe's gain and
    loss in turn, the first vertex, the vertices, the first index and the indices. Indices count from a mesh's own
    first vertex."""
    found, vertex, index = [], 0, 0
    for part in parts:
        vertices, indices = len(part["places"]), part["indices"].size
        found.append([vertex, vertices, index, indices])
        vertex, index = vertex + vertices, index + indices
    kinds = {"places": "u16", "normals": "i8", "atoms": "u8", "indices": "u16"}
    return {"parts": found, **{name: put(np.concatenate([part[name] for part in parts]), kind) for name, kind in kinds.items()}}


def lasting(step: dict) -> list[tuple[int, int]]:
    """The bonds of a manifest step that are there from its start to its end, as pairs of atom rows."""
    return [tuple(bond["atoms"]) for bond in step["bonds"] if bond["order_start"] >= 0.75 and bond["order_end"] >= 0.75]


def regions(change: np.ndarray, solution: Solution, points: np.ndarray, spacing: float, bonds: list[tuple[int, int]]) -> dict:
    """What the change field comes to around each atom and each bond, in electrons: gained, or lost when negative. An atom's is
    its Hirshfeld share of the field; a bond's, the field in the ellipsoid that has the two atoms at its foci and reaches
    `AROUND` Å round them in all, where a π bond's lobes are as well as a σ bond's middle."""
    volume = spacing ** 3
    around = []
    for a, b in bonds:
        one, other = (np.linalg.norm(points - solution.positions[i], axis=1) for i in (a, b))
        length = np.linalg.norm(solution.positions[a] - solution.positions[b])
        around.append(round(float(change[one + other < length + AROUND].sum() * volume), 3) + 0.0)
    return {"atoms": [round(float(v), 3) + 0.0 for v in solution.weights(points) @ change * volume], "bonds": around}


def telling(moved: list[float]) -> int:
    """The first keyframe by which half of the most electrons that the step moves have moved: late enough that the change
    shows, early enough that the bonds that form and those that break are both still drawn."""
    return next(k for k, electrons in enumerate(moved) if electrons >= max(moved) / 2)


def compute(definition: str | Path, folder: str | Path, cache: str | Path | None = None, log=print) -> tuple[dict, bytes]:
    """The density of the lesson package in `folder`, built from the definition at `definition`: density.json's
    contents, and density.bin's. With `cache`, the keyframes' orbitals are kept there."""
    from . import exercises, splats

    defn = definitions.load(definition)
    stored = package.read(folder)
    elements = [atom["element"] for atom in stored.manifest["atoms"]]
    blob = bytearray()

    def put(array: np.ndarray, dtype: str) -> dict:
        blob.extend(bytes(-len(blob) % package.ALIGN))
        view = {"offset": len(blob), "dtype": dtype, "shape": list(array.shape)}
        blob.extend(np.ascontiguousarray(array, package.DTYPES[dtype]).tobytes())
        return view

    rows = {atom["map"]: i for i, atom in enumerate(stored.manifest["atoms"])}
    compare = exercises.arrow_key(defn, rows, "EX-D-COMPARE") if "EX-D-COMPARE" in defn.exercises else None
    steps = []
    for step in stored.manifest["steps"]:
        positions = stored.arrays[step["id"]]["positions"].astype(float)
        frames, bonds = keyframes(step), lasting(step)
        solutions = []
        for k in frames:
            solutions.append(cached(Path(cache) if cache else None, f"{step['id']}-{k:04d}", elements, positions[k],
                                    defn.charge, defn.multiplicity - 1, defn.solvent))
            log(f"{step['id']} frame {k}: solved")
        cubes, kept = [], {name: [] for name in ISOVALUES}
        checks = {name: {"moved": [], "integral": [], "surface": []} for name in ISOVALUES}
        for k, solution in zip(frames, solutions):
            corner, spacing = cube(positions[k])
            points = points_of(corner, spacing)
            cubes.append({"corner": [round(float(v), 5) + 0.0 for v in corner], "edge": round(spacing * (POINTS - 1), 5)})
            fields = {"deformation": solution.deformation,
                      "change": lambda at: solution.deformation(at) - carried(solutions[0], positions[k], bonds, at)}
            for name, field in fields.items():
                values = field(points) if name == "deformation" or k else np.zeros(len(points))  # no change yet at frame 0
                found, off = meshes(field, values, corner, spacing, ISOVALUES[name], elements, positions[k])
                kept[name] += [quantized(mesh, corner, spacing * (POINTS - 1), positions[k]) for mesh in found]
                check = checks[name]
                check["moved"].append(round(float(np.maximum(values, 0).sum() * spacing ** 3), 3))
                check["integral"].append(round(float(values.sum() * spacing ** 3), 3) + 0.0)
                check["surface"].append(off)
                log(f"{step['id']} frame {k}: {name} moves {check['moved'][-1]:.3f} e, integral {check['integral'][-1]:+.3f} e, "
                    f"{sum(len(mesh.triangles) for mesh in found)} triangles, off by {off[0]:.3f} Å")
        fitted = splats.sequence(solutions, log=lambda check: log(f"{step['id']} splats: {check}"))
        owners = splats.anchors(fitted, [positions[k] for k in frames])
        checks["total"] = {"electrons": solutions[0].valence_electrons}
        for splat, solution in zip(fitted, solutions):
            for name, value in splats.check(splat, solution).items():
                checks["total"].setdefault(name, []).append(value)
        steps.append({"id": step["id"], "keyframes": frames, "cubes": cubes,
                      **{name: joined(kept[name], put) for name in ISOVALUES},
                      "splats": {"atoms": owners.tolist(), **put(np.array([
                          splats.packed(splat, positions[k][owners]) for splat, k in zip(fitted, frames)]), "f32")},
                      "checks": checks})
        if compare and compare["step"] == step["id"]:
            at = telling(checks["change"]["moved"])
            corner, spacing = cube(positions[frames[at]])
            points = points_of(corner, spacing)
            change = solutions[at].deformation(points) - carried(solutions[0], positions[frames[at]], bonds, points)
            compare["regions"] = {"frame": frames[at], **regions(
                change, solutions[at], points, spacing, [tuple(bond["atoms"]) for bond in step["bonds"]])}
            log(f"{step['id']} EX-D-COMPARE at frame {frames[at]}: {compare['regions']}")
    data = {"schema": SCHEMA, "method": level(defn.solvent), "isovalues": ISOVALUES,
            "binary": {"uri": BINARY, "byte_length": len(blob), "sha256": hashlib.sha256(blob).hexdigest()},
            "steps": steps, **({"exercises": [compare]} if compare else {})}
    return data, bytes(blob)


def write(data: dict, blob: bytes, folder: str | Path) -> Path:
    path = Path(folder) / DATA
    (Path(folder) / BINARY).write_bytes(blob)
    path.write_text(package.pretty(data) + "\n", encoding="utf-8", newline="\n")
    return path


def read(folder: str | Path) -> tuple[dict, dict[str, dict]]:
    """density.json of the package in `folder`, and each step's arrays: step id -> "splats" -> values, and for a signed
    field, step id -> name -> array -> values."""
    data = json.loads((Path(folder) / DATA).read_text(encoding="utf-8"))
    blob = (Path(folder) / BINARY).read_bytes()
    return data, {step["id"]: {"splats": package.array(blob, step["splats"]),
                               **{name: {part: package.array(blob, step[name][part]) for part in MESH} for name in ISOVALUES}}
                  for step in data["steps"]}


def validate(folder: str | Path) -> list[str]:
    """Problems with the density beside the lesson in `folder`; an empty list when it is sound, or there is none."""
    import jsonschema

    folder = Path(folder)
    if not (folder / DATA).exists():
        return []
    try:
        data = json.loads((folder / DATA).read_text(encoding="utf-8"))
        blob = (folder / BINARY).read_bytes()
    except (OSError, ValueError) as exc:
        return [str(exc)]
    errors = sorted(jsonschema.Draft202012Validator(definitions.schema("density")).iter_errors(data),
                    key=lambda e: list(e.absolute_path))
    if errors:
        return [f"{DATA}: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in errors]
    if len(blob) != data["binary"]["byte_length"] or hashlib.sha256(blob).hexdigest() != data["binary"]["sha256"]:
        return [f"{BINARY} is not the file {DATA} was written with"]
    stored = package.read(folder)
    lesson = {step["id"]: step for step in stored.manifest["steps"]}
    atoms, problems = len(stored.manifest["atoms"]), []
    for step in data["steps"]:
        where = f"{DATA}: steps/{step['id']}"
        if step["id"] not in lesson:
            problems.append(f"{where}: the lesson has no such step")
            continue
        frames = step["keyframes"]
        if frames != keyframes(lesson[step["id"]]):
            problems.append(f"{where}: the keyframes are not the step's")
            continue
        expected = [("splats", step["splats"], [len(frames), len(step["splats"]["atoms"]), 10])]
        for name in ISOVALUES:
            parts = step[name]["parts"]
            if len(parts) != 2 * len(frames):
                problems.append(f"{where}/{name}: {len(parts)} meshes for {len(frames)} keyframes")
            vertices, indices = sum(part[1] for part in parts), sum(part[3] for part in parts)
            for part, shape in (("places", [vertices, 4]), ("normals", [vertices, 4]), ("atoms", [vertices, 4]),
                                ("indices", [indices // 3, 3])):
                expected.append((f"{name}/{part}", step[name][part], shape))
        for name, view, shape in expected:
            size = int(np.prod(view["shape"])) * package.DTYPES[view["dtype"]].itemsize
            if view["shape"] != shape:
                problems.append(f"{where}/{name}: shape {view['shape']}, expected {shape}")
            elif view["offset"] + size > len(blob):
                problems.append(f"{where}/{name}: runs past the end of {BINARY}")
        if problems:
            continue
        for name in ISOVALUES:
            indices = package.array(blob, step[name]["indices"]).ravel()
            if any(indices[first:first + count].max(initial=0) >= max(vertices, 1) for _, vertices, first, count in step[name]["parts"]):
                problems.append(f"{where}/{name}: a triangle's index is past its mesh's vertices")
            if package.array(blob, step[name]["atoms"]).max(initial=0) >= atoms:
                problems.append(f"{where}/{name}: atom index out of range")
        positions = stored.arrays[step["id"]]["positions"].astype(float)
        if len(step["cubes"]) != len(frames):
            problems.append(f"{where}/cubes: {len(step['cubes'])} cubes for {len(frames)} keyframes")
        for k, box in zip(frames, step["cubes"]):
            corner, spacing = cube(positions[k])
            if not np.allclose(box["corner"], corner, atol=1e-3) or abs(box["edge"] - spacing * (POINTS - 1)) > 1e-3:
                problems.append(f"{where}/cubes: frame {k}'s is not around the lesson's atoms: the lesson was rebuilt?")
                break
        if max(step["splats"]["atoms"]) >= atoms:
            problems.append(f"{where}/splats: atom index out of range")
        splats = package.array(blob, step["splats"])
        if not np.isfinite(splats).all() or (splats[:, :, 0] <= 0).any():
            problems.append(f"{where}/splats: a weight that is not positive, or a value that is not finite")
    for key in data.get("exercises", []):
        step = lesson.get(key["step"])
        if step is None or len(key["regions"]["atoms"]) != atoms or len(key["regions"]["bonds"]) != len(step["bonds"]):
            problems.append(f"{DATA}: exercises/{key['id']}: its regions are not the step's atoms and bonds")
    return problems


def table(folder: str | Path) -> str:
    """The checks of the density beside the lesson in `folder`, as Markdown: a row per keyframe. The columns are those of
    `splats.check` (total) and, for each signed field, the electrons moved, the integral and how far the drawn surface lies
    from the field's own (mean / 95th percentile, Å)."""
    data = json.loads((Path(folder) / DATA).read_text(encoding="utf-8"))
    rows = []
    for step in data["steps"]:
        total = step["checks"]["total"]
        rows += [f"**{step['id']}**: {len(step['splats']['atoms'])} splats, {total['electrons']:g} valence electrons; {data['method']}",
                 "", "| Frame | Count error | L1 | L1 seen | L1 column | Surface | Δρ moved | ∫Δρ | Δρ surface | Change moved | ∫change | "
                 "Change surface |", "|" + "---:|" * 12]
        for i, frame in enumerate(step["keyframes"]):
            cells = [str(frame), f"{100 * (total['count'][i] / total['electrons'] - 1):+.2f}%"]
            cells += [f"{100 * total[name][i]:.1f}%" for name in ("l1", "seen", "column")] + [f"{total['surface'][i]:.3f}"]
            for name in ISOVALUES:
                check = step["checks"][name]
                cells += [f"{check['moved'][i]:.2f}", f"{check['integral'][i]:+.3f}", "{:.3f} / {:.3f}".format(*check["surface"][i])]
            rows.append("| " + " | ".join(cells) + " |")
        rows.append("")
    return "\n".join(rows)
