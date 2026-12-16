"""Load reaction definitions (content/reactions/*.yaml) and check them.

`load` validates a file against schema/reaction.schema.json. `check` then looks
for chemical inconsistencies the schema cannot see: unmapped atoms, charge or
hydrogen balance, bond changes that the hints do not declare, CIP labels that
disagree with RDKit, arrows that point at the wrong things, and arrow sets that
do not turn a step's first intermediate into its second. A lesson about
conformations names each conformer by dihedrals, and each step turns one of them;
`check` makes sure those dihedrals run along bonds, and that no bond changes.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path

import jsonschema
import yaml
from rdkit import Chem

from . import structures
from .analysis import arrows

SCHEMA_DIR = Path(os.environ.get("ORGOXR_SCHEMA_DIR", Path(__file__).resolve().parents[2] / "schema"))

Pair = frozenset[int]


class DefinitionError(ValueError):
    """The file cannot be read as a reaction definition."""


@dataclass(frozen=True)
class Intermediate:
    id: str
    name: str
    smiles: str
    mol: Chem.Mol
    expected_cip: dict[int, str]
    dihedrals: tuple[tuple[int, int, int, int, float], ...] = ()  # the conformation: (a, b, c, d, degrees)
    held: tuple[tuple[int, int, float], ...] = ()  # a summary step's structure that is no minimum: (a, b, Å) kept

    def dihedral(self, atoms: tuple[int, ...]) -> float | None:
        """The value this conformer declares for the dihedral a–b–c–d (or d–c–b–a), if any."""
        for *quad, value in self.dihedrals:
            if tuple(quad) in (tuple(atoms), tuple(atoms)[::-1]):
                return float(value)
        return None


@dataclass(frozen=True)
class Step:
    id: str
    source: str
    target: str
    kind: str
    forming: frozenset[Pair]
    breaking: frozenset[Pair]
    collinear: tuple[int, ...]
    anti_periplanar: tuple[int, ...]
    arrows: tuple[dict, ...]
    approach: bool
    departure: bool
    attack_angle: tuple = ()  # (nucleophile, centre, reference, degrees), or empty
    dihedral: tuple[int, ...] = ()  # (a, b, c, d) a conformation step turns, or empty

    @property
    def complete(self) -> bool:
        """Whether the step's two intermediates hold every atom that takes part, so that its arrows can be derived
        and checked: any irc or scan step, and a summary step that lists its bonds. One that lists none is a
        sketch, with reagents left out."""
        return self.kind in ("irc", "scan") or (self.kind == "summary" and bool(self.forming or self.breaking))


@dataclass(frozen=True)
class ReactionDefinition:
    id: str
    module: str
    title: str
    solvent: str | None
    charge: int
    multiplicity: int
    intermediates: dict[str, Intermediate]
    steps: tuple[Step, ...]
    exercises: tuple[str, ...]


@cache
def schema(name: str) -> dict:
    return json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def load(path: str | Path) -> ReactionDefinition:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    errors = sorted(jsonschema.Draft202012Validator(schema("reaction")).iter_errors(raw), key=lambda e: list(e.absolute_path))
    if errors:
        lines = [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in errors]
        raise DefinitionError(f"{path} does not match the reaction schema:\n  " + "\n  ".join(lines))
    return _with_derived_arrows(_build(raw))


def sha256(path: str | Path) -> str:
    """SHA-256 of a definition as canonical JSON (sorted keys, no whitespace), so that
    line endings, comments and formatting do not change it."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    canonical = json.dumps(raw, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _pairs(items: list | None) -> frozenset[Pair]:
    return frozenset(frozenset(pair) for pair in items or [])


def _build(raw: dict) -> ReactionDefinition:
    intermediates = {}
    for key, item in raw["intermediates"].items():
        try:
            mol = structures.parse(item["smiles"])
        except ValueError as exc:
            raise DefinitionError(f"intermediate {key}: {exc}") from None
        cip = {int(k): v for k, v in (item.get("cip") or {}).items()}
        dihedrals = tuple((*map(int, value[:4]), float(value[4])) for value in item.get("dihedrals") or ())
        held = tuple((int(a), int(b), float(length)) for a, b, length in item.get("held") or ())
        intermediates[key] = Intermediate(key, item["name"], item["smiles"], mol, cip, dihedrals, held)
    steps = []
    for item in raw["steps"]:
        hints = item.get("hints") or {}
        steps.append(Step(
            id=item["id"], source=item["from"], target=item["to"], kind=item["kind"],
            forming=_pairs(hints.get("forming")), breaking=_pairs(hints.get("breaking")),
            collinear=tuple(hints.get("collinear") or ()), anti_periplanar=tuple(hints.get("anti_periplanar") or ()),
            arrows=tuple(item.get("arrows") or ()), approach=item.get("approach", False), departure=item.get("departure", False),
            attack_angle=tuple(hints.get("attack_angle") or ()), dihedral=tuple(hints.get("dihedral") or ()),
        ))
    return ReactionDefinition(
        id=raw["id"], module=raw["module"], title=raw["title"], solvent=raw.get("solvent"),
        charge=raw["charge"], multiplicity=raw["multiplicity"], intermediates=intermediates,
        steps=tuple(steps), exercises=tuple(raw.get("exercises") or ()),
    )


def _with_derived_arrows(defn: ReactionDefinition) -> ReactionDefinition:
    """A step that changes bonds and writes no arrows gets the arrows its two intermediates imply, when they
    imply one set (FR-P08, `analysis.arrows.derive`). When they allow several, as a cyclic step does (either
    way round), the definition must write one; `check` says so."""
    steps = []
    for step in defn.steps:
        if (step.arrows or not step.complete or step.dihedral
                or not {step.source, step.target} <= defn.intermediates.keys()):
            steps.append(step)
            continue
        found, orders = _derived(defn, step)
        if len(found) == 1 and found[0]:
            step = replace(step, arrows=tuple(arrows.as_arrows(found[0], orders)))
        steps.append(step)
    return replace(defn, steps=tuple(steps))


def _derived(defn: ReactionDefinition, step: Step) -> tuple[list[frozenset], dict]:
    """The arrow sets the step's intermediates allow, and the first one's bond orders."""
    try:
        before, after = numbered(defn, step.source), numbered(defn, step.target)
    except Exception:  # a structure check reports what is wrong with the intermediates
        return [], {}
    orders = structures.bond_orders(before)
    return arrows.derive(orders, structures.lone_pairs(before), structures.bond_orders(after),
                         structures.lone_pairs(after)), orders


def _first_h_map(defn: ReactionDefinition) -> int:
    """The first map number given to a hydrogen that the definition does not number itself."""
    return 1 + max(max(structures.atom_maps(i.mol), default=0) for i in defn.intermediates.values())


def numbered(defn: ReactionDefinition, key: str) -> Chem.Mol:
    """An intermediate with every hydrogen as an atom that carries a stable map number."""
    return structures.with_numbered_hydrogens(defn.intermediates[key].mol, _first_h_map(defn))


def spectator_hydrogens(defn: ReactionDefinition) -> dict[int, list[int]]:
    """Hydrogens the definition does not number itself, grouped by parent: parent map
    number -> their map numbers. They stay on their parent, so siblings may trade labels."""
    first = _first_h_map(defn)
    groups: dict[int, list[int]] = {}
    for atom in numbered(defn, next(iter(defn.intermediates))).GetAtoms():
        if atom.GetAtomicNum() == 1 and atom.GetAtomMapNum() >= first:
            groups.setdefault(atom.GetNeighbors()[0].GetAtomMapNum(), []).append(atom.GetAtomMapNum())
    return {parent: sorted(maps) for parent, maps in sorted(groups.items())}


def atom_order(defn: ReactionDefinition) -> list[tuple[int, str]]:
    """Every atom of the lesson, hydrogens included, as (map number, element) in map order."""
    return sorted(structures.atom_maps(numbered(defn, next(iter(defn.intermediates)))).items())


def check(defn: ReactionDefinition) -> list[str]:
    """Chemical consistency problems; an empty list means the definition is sound."""
    problems = []
    for key, inter in defn.intermediates.items():
        if unmapped := structures.unmapped_heavy_atoms(inter.mol):
            problems.append(f"{key}: heavy atoms without a map number: {', '.join(unmapped)}")
        if dupes := structures.duplicate_maps(inter.mol):
            problems.append(f"{key}: map numbers used twice: {dupes}")
        if (charge := structures.formal_charge(inter.mol)) != defn.charge:
            problems.append(f"{key}: total formal charge is {charge:+d}, but the definition says {defn.charge:+d}")
        problems.extend(f"{key}: {p}" for p in _check_dihedrals(inter.dihedrals, structures.bonds(inter.mol)))
        if inter.held:
            if stray := sorted({n for a, b, _ in inter.held for n in (a, b)} - set(structures.atom_maps(inter.mol))):
                problems.append(f"{key}: held distances use unknown atoms {stray}")
            if not any(step.kind == "summary" and step.target == key for step in defn.steps):
                problems.append(f"{key}: held distances are for a structure that a summary step reaches")
        labels = structures.cip_labels(inter.mol)
        for number, expected in sorted(inter.expected_cip.items()):
            if labels.get(number) != expected:
                problems.append(f"{key}: atom {number} should be {expected}, but RDKit's CIP labeler gives {labels.get(number, 'no stereocentre')}")

    first_key, first = next(iter(defn.intermediates.items()))
    first_maps, first_h = structures.atom_maps(first.mol), structures.hydrogen_count(first.mol)
    for key, inter in defn.intermediates.items():
        maps = structures.atom_maps(inter.mol)
        if maps != first_maps:
            changed = sorted(set(maps.items()) ^ set(first_maps.items()))
            problems.append(f"{key}: mapped atoms differ from {first_key}: {changed}")
        if (h := structures.hydrogen_count(inter.mol)) != first_h:
            problems.append(f"{key}: has {h} hydrogens, but {first_key} has {first_h}")

    for step in defn.steps:
        problems.extend(_check_step(defn, step))
    if 0 < sum(step.kind == "static" for step in defn.steps) < len(defn.steps):
        problems.append("a lesson of static steps (stereoisomers) has no other kind of step")
    return problems


def _fmt(pairs: frozenset[Pair] | set[Pair]) -> str:
    return str(sorted(sorted(p) for p in pairs))


def _check_step(defn: ReactionDefinition, step: Step) -> list[str]:
    where = f"step {step.id}"
    missing = [k for k in (step.source, step.target) if k not in defn.intermediates]
    if missing:
        return [f"{where}: unknown intermediate {', '.join(missing)}"]
    before_mol, after_mol = defn.intermediates[step.source].mol, defn.intermediates[step.target].mol
    before, after = structures.bonds(before_mol), structures.bonds(after_mol)
    problems = []
    if step.kind == "static" and step.source != step.target:
        problems.append(f"{where}: a static step shows one stereoisomer, so it goes from {step.source} to itself")
    sketch = step.kind == "summary" and not step.complete
    if not sketch:
        if (after - before) != step.forming:
            problems.append(f"{where}: bonds formed are {_fmt(after - before)}, but hints.forming lists {_fmt(step.forming)}")
        if (before - after) != step.breaking:
            problems.append(f"{where}: bonds broken are {_fmt(before - after)}, but hints.breaking lists {_fmt(step.breaking)}")

    h_before, h_after = structures.unmapped_hydrogens_by_map(before_mol), structures.unmapped_hydrogens_by_map(after_mol)
    if moved := sorted(n for n in h_before.keys() & h_after.keys() if h_before[n] != h_after[n]):
        problems.append(f"{where}: the hydrogen count changes on atoms {moved}; give the moving hydrogens their own map numbers")

    known = set(structures.atom_maps(before_mol))
    if step.dihedral:
        problems.extend(_check_turn(defn, step, before, after))
    for name, atoms in (("collinear", step.collinear), ("anti_periplanar", step.anti_periplanar),
                        ("attack_angle", step.attack_angle[:3]), ("dihedral", step.dihedral)):
        if unknown := [n for n in atoms if n not in known]:
            problems.append(f"{where}: hints.{name} uses unknown atoms {unknown}")
    if not step.arrows and step.complete and not step.dihedral and before != after and not problems:
        found, _ = _derived(defn, step)
        problems.append(f"{where}: writes no arrows, and the intermediates allow "
                        + (f"{len(found)} sets of them (a cyclic step runs either way round): write one" if found
                           else "none (an odd number of electrons moves, or a pair would jump between atoms)"))
    sites = [f"{where}, arrow {index}: {p}" for index, arrow in enumerate(step.arrows, 1)
             for p in _check_arrow(arrow, known, before, after)]
    problems.extend(sites)
    if step.arrows and not sites and not sketch and not problems:
        problems.extend(f"{where}, arrows: {p}" for p in _bookkeeping(defn, step))
    return problems


def _check_dihedrals(dihedrals, graph: set[Pair]) -> list[str]:
    """Each declared dihedral runs along three bonds, a–b, b–c and c–d."""
    return [f"dihedral {list(quad)} does not run along bonds"
            for *quad, _ in dihedrals if not _chain(quad, graph)]


def _chain(quad, graph: set[Pair]) -> bool:
    return len(set(quad)) == 4 and all(frozenset(pair) in graph for pair in zip(quad, quad[1:]))


def _check_turn(defn: ReactionDefinition, step: Step, before: set[Pair], after: set[Pair]) -> list[str]:
    """A step that turns a dihedral is an irc step, changes no bond, and goes to a conformer that declares
    a value for that dihedral; the first step starts from one that declares its conformation."""
    where, problems = f"step {step.id}", []
    if step.kind != "irc":
        problems.append(f"{where}: a step that turns a dihedral is an irc step")
    if before != after or step.forming or step.breaking:
        problems.append(f"{where}: a step that turns a dihedral changes no bond")
    if not _chain(step.dihedral, before):
        problems.append(f"{where}: hints.dihedral {list(step.dihedral)} does not run along bonds")
    if defn.intermediates[step.target].dihedral(step.dihedral) is None:
        problems.append(f"{where}: {step.target} declares no value for the dihedral {list(step.dihedral)}")
    if step is defn.steps[0] and not defn.intermediates[step.source].dihedrals:
        problems.append(f"{where}: {step.source} declares no dihedrals, so its conformation is not known")
    return problems


def _bookkeeping(defn: ReactionDefinition, step: Step) -> list[str]:
    """Gate 5: the arrows, applied to the step's first intermediate, give its second. A summary step that
    lists no bonds only sketches what happens, with reagents the intermediates leave out: not checked."""
    before, after = (numbered(defn, key) for key in (step.source, step.target))
    expected = structures.bond_orders(after)
    orders, pairs, problems = arrows.push(structures.bond_orders(before), structures.lone_pairs(before), step.arrows,
                                          expected)
    if problems:
        return problems
    found = []
    for bond in sorted(orders.keys() | expected.keys(), key=sorted):
        if orders.get(bond, 0) != expected.get(bond, 0):
            a, b = sorted(bond)
            found.append(f"they leave {a}-{b} at order {orders.get(bond, 0)}, but {step.target} has {expected.get(bond, 0)}")
    wanted = structures.lone_pairs(after)
    found += [f"they leave atom {n} with {pairs[n]} lone pairs, but {step.target} has {wanted[n]}"
              for n in sorted(wanted) if pairs.get(n, 0) != wanted[n]]
    return found


def _check_arrow(arrow: dict, known: set[int], before: set[Pair], after: set[Pair]) -> list[str]:
    source, sink = arrow["from"], arrow["to"]
    problems = []
    if "atom" in source:
        problems.append("an arrow starts at a lone pair or a bond, not at an atom")
    for role, site, graph, when in (("source", source, before, "before"), ("sink", sink, after, "after")):
        if "bond" in site:
            pair = frozenset(site["bond"])
            if not pair <= known:
                problems.append(f"{role} bond {sorted(pair)} uses unknown atoms")
            elif pair not in graph:
                problems.append(f"{role} bond {sorted(pair)} does not exist {when} the step")
        elif (number := site.get("lone_pair", site.get("atom"))) not in known:
            problems.append(f"{role} atom {number} is unknown")
    return problems
