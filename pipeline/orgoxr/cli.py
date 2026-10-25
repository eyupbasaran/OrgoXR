"""Command line: `orgoxr validate FILE...` and `orgoxr info FILE`."""

from __future__ import annotations

import argparse
import sys

from . import definitions, structures


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="orgoxr", description="OrgoXR mechanism compiler")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check reaction definitions against the schema and for chemical consistency")
    validate.add_argument("files", nargs="+")
    info = commands.add_parser("info", help="summarize a reaction definition")
    info.add_argument("file")
    args = parser.parse_args(argv)
    return _validate(args.files) if args.command == "validate" else _info(args.file)


def _validate(files: list[str]) -> int:
    failed = 0
    for path in files:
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


if __name__ == "__main__":
    sys.exit(main())
