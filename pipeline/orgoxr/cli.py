"""Command line: `orgoxr validate PATH...`, `orgoxr info FILE`, `orgoxr build FILE`,
`orgoxr package FILE --frames FRAMES` and `orgoxr variants`, among others."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import definitions, density, lesson, package, structures

LESSONS = Path(__file__).resolve().parents[2] / "client" / "public" / "lessons"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="orgoxr", description="OrgoXR mechanism compiler")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check reaction definitions (files) and lesson packages (folders)")
    validate.add_argument("paths", nargs="+")
    info = commands.add_parser("info", help="summarize a reaction definition")
    info.add_argument("file")
    make = commands.add_parser("build", help="compute a definition's lesson from scratch; write the package if every gate passes")
    make.add_argument("file")
    make.add_argument("--out", help="package folder (default: client/public/lessons/<definition file name>)")
    make.add_argument("--work", help="folder for the frames, the package and report.json (default: ~/orgoxr-runs/<name>/build)")
    pack = commands.add_parser("package", help="write a definition's lesson package from its computed frames")
    pack.add_argument("file")
    pack.add_argument("--frames", action="append", required=True, metavar="[STEP=]FRAMES",
                      help="frames.npz of a step, as `orgoxr build` writes it; name the step when there are several")
    pack.add_argument("--out", help="package folder (default: client/public/lessons/<definition file name>)")
    derive = commands.add_parser("arrows", help="derive each step's curved arrows from its intermediates and compare them with the written ones")
    derive.add_argument("files", nargs="+")
    dense = commands.add_parser("density", help="add the electron density (density.json, density.bin) to a built lesson package")
    dense.add_argument("file")
    dense.add_argument("--package", help="package folder (default: client/public/lessons/<definition file name>)")
    dense.add_argument("--report", action="store_true", help="compute nothing: print the checks of the package's density as a table")
    dense.add_argument("--cache", help="folder that keeps the single points' orbitals, so a second run does not repeat them")
    vary = commands.add_parser("variants", help="write the R/S practice variants' definitions (FR-X05)")
    vary.add_argument("--count", type=int, default=None, help="how many (default: as committed, 20)")
    vary.add_argument("--seed", type=int, default=None, help="the shuffle's seed (default: as committed)")
    vary.add_argument("--out", default=str(Path(__file__).resolve().parents[2] / "content" / "reactions"),
                      help="folder for the definitions (default: content/reactions)")
    review = commands.add_parser("review", help="write the arrow review sheet (FR-X07), or score a judged one")
    review.add_argument("--out", default=str(Path(__file__).resolve().parents[2] / "docs" / "review" / "arrows.csv"),
                        help="where to write the sheet (default: docs/review/arrows.csv)")
    review.add_argument("--score", metavar="SHEET", help="score a judged sheet instead of writing one")
    args = parser.parse_args(argv)
    if args.command == "review":
        return _review(args.out, args.score)
    if args.command == "variants":
        from . import variants
        paths = variants.write(args.out, args.count or variants.COUNT, args.seed if args.seed is not None else variants.SEED)
        for path in paths:
            print(path)
        return 0
    if args.command == "validate":
        return _validate(args.paths)
    if args.command == "info":
        return _info(args.file)
    if args.command == "build":
        return _build(args.file, args.out, args.work)
    if args.command == "arrows":
        return _arrows(args.files)
    if args.command == "density":
        return _density(args.file, args.package, args.cache, args.report)
    return _package(args.file, args.frames, args.out)


def _review(out: str, judged: str | None) -> int:
    from . import review

    if judged:
        result = review.score(judged)
        print(f"drawn sets: {result['drawn']}")
        print(f"alternatives: {result['alternatives']}")
        if result["agreement"] is not None:
            print(f"drawn sets judged canonical: {result['agreement']:.1%}")
        for line in result["unknown"]:
            print(f"unknown verdict, {line}")
        for line in result["corrections"]:
            print(f"correction, {line}")
        return 1 if result["unknown"] else 0
    rows = review.sheet(Path(__file__).resolve().parents[2] / "content" / "reactions")
    path = review.write(rows, out)
    steps = len({(row["lesson"], row["step"]) for row in rows})
    print(f"{path}: {len(rows)} arrow sets of {steps} steps")
    return 0


def _validate(paths: list[str]) -> int:
    failed = 0
    for path in paths:
        if Path(path).is_dir():
            problems = package.validate(path) or density.validate(path)
        else:
            try:
                problems = definitions.check(definitions.load(path))
            except definitions.DefinitionError as exc:
                problems = [str(exc)]
        print(f"{'FAIL' if problems else 'ok  '} {path}")
        for problem in problems:
            print(f"  - {problem}")
        failed += bool(problems)
    return 1 if failed else 0


def _info(path: str) -> int:
    defn = definitions.load(path)
    print(f"{defn.id} ({defn.module}): {defn.title}")
    print(f"  solvent {defn.solvent or 'gas phase'}, charge {defn.charge:+d}, multiplicity {defn.multiplicity}")
    order = definitions.atom_order(defn)
    print(f"  {len(order)} atoms: {' '.join(f'{element}{number}' for number, element in order)}")
    for key, inter in defn.intermediates.items():
        labels = ", ".join(f"{n}:{label}" for n, label in sorted(structures.cip_labels(inter.mol).items())) or "none"
        print(f"  {key}: {inter.name} (stereocentres {labels})")
    for step in defn.steps:
        forming = sorted(sorted(p) for p in step.forming)
        breaking = sorted(sorted(p) for p in step.breaking)
        print(f"  {step.id}: {step.source} -> {step.target} [{step.kind}] forming {forming}, breaking {breaking}")
    return 0


def _build(path: str, out: str | None, work: str | None) -> int:
    from . import build  # needs the compute environment (tblite, Sella), which the other commands do not

    try:
        result = build.build(path, out or LESSONS / Path(path).stem, work)
    except build.BuildError as exc:
        print(f"FAIL {path}: {exc}")
        return 1
    for key, checks in result.checks.items():
        for check in checks:
            print(f"{'PASS' if check.passed else 'FAIL'}  {key}: {check.name}: {check.detail}")
    for step_id, section in result.report["steps"].items():
        if "seconds" in section:  # the isomers of a stereochemistry lesson are timed together
            print(f"{step_id}: " + ", ".join(f"{stage} {seconds} s" for stage, seconds in section["seconds"].items()))
    if isinstance(result.report.get("seconds"), (int, float)):
        print(f"isomers: {result.report['seconds']} s")
    if result.package:
        print(f"package written to {result.package}")
    else:
        print(f"a check failed: the package is only in {result.work / 'package'}")
    print(f"report in {result.work / 'report.json'}")
    return 0 if result.package else 1


def _arrows(paths: list[str]) -> int:
    """Each step's arrow sets as its intermediates imply them, and whether the written arrows are one."""
    from .analysis import arrows

    failed = 0
    for path in paths:
        raw = definitions._build(definitions.yaml.safe_load(Path(path).read_text(encoding="utf-8")))
        for step in raw.steps:
            if not step.complete or step.dihedral:
                continue
            found, orders = definitions._derived(raw, step)
            after = structures.bond_orders(definitions.numbered(raw, step.target))
            if not found or found == [frozenset()]:
                print(f"{path} {step.id}: {'no arrow set fits' if not found else 'no bond changes'}")
                failed += not found
                continue
            written = arrows.moves_of(step.arrows, orders, after) if step.arrows else None
            verdict = ("no arrows written" if written is None else "written set is one of them" if written in found
                       else "WRITTEN SET IS NOT ONE OF THEM")
            failed += written is not None and written not in found
            print(f"{path} {step.id}: {len(found)} set{'s' if len(found) > 1 else ''}; {verdict}")
            for k, moves in enumerate(found, 1):
                print(f"  {k}. " + "; ".join(f"{_site(a['from'])} -> {_site(a['to'])}" for a in arrows.as_arrows(moves, orders)))
    return 1 if failed else 0


def _site(site: dict) -> str:
    (kind, value), = site.items()
    return f"{kind.replace('_', ' ')} {'-'.join(map(str, value)) if isinstance(value, list) else value}"


def _density(path: str, folder: str | None, cache: str | None, report: bool) -> int:
    folder = Path(folder) if folder else LESSONS / Path(path).stem
    if report:
        print(density.table(folder))
        return 0
    data, blob = density.compute(path, folder, cache, log=lambda line: print(line, flush=True))
    print(f"density written to {density.write(data, blob, folder)}")
    return 0


def _package(path: str, sources: list[str], out: str | None) -> int:
    steps = [step.id for step in definitions.load(path).steps]
    frames = {}
    for source in sources:
        step, _, file = source.rpartition("=")
        if not step and len(steps) > 1:
            raise SystemExit(f"{path} has steps {', '.join(steps)}: name the step, as in --frames {steps[0]}={file}")
        frames[step or steps[0]] = lesson.StepFrames.load(file)
    folder = package.write(lesson.assemble(path, frames), out or LESSONS / Path(path).stem)
    return _validate([str(folder)])


if __name__ == "__main__":
    sys.exit(main())
