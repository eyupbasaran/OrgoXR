"""Command line: `orgoxr validate PATH...`, `orgoxr info FILE` and `orgoxr package FILE --frames FRAMES`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import definitions, lesson, package, structures

LESSONS = Path(__file__).resolve().parents[2] / "client" / "public" / "lessons"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="orgoxr", description="OrgoXR mechanism compiler")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check reaction definitions (files) and lesson packages (folders)")
    validate.add_argument("paths", nargs="+")
    info = commands.add_parser("info", help="summarize a reaction definition")
    info.add_argument("file")
    pack = commands.add_parser("package", help="write a definition's lesson package from its computed frames")
    pack.add_argument("file")
    pack.add_argument("--frames", action="append", required=True, metavar="[STEP=]FRAMES",
                      help="frames.npz of a step, as the B1.1 script writes it; name the step when there are several")
    pack.add_argument("--out", help="package folder (default: client/public/lessons/<definition file name>)")
    args = parser.parse_args(argv)
    if args.command == "validate":
        return _validate(args.paths)
    if args.command == "info":
        return _info(args.file)
    return _package(args.file, args.frames, args.out)


def _validate(paths: list[str]) -> int:
    failed = 0
    for path in paths:
        if Path(path).is_dir():
            problems = package.validate(path)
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
