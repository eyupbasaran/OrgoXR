# pipeline

The mechanism compiler. It turns reaction definitions in [`content/reactions/`](../content/reactions/) into lesson packages. The design is in [docs/build/02-reaction-pipeline.md](../docs/build/02-reaction-pipeline.md) and [docs/build/04-animation.md](../docs/build/04-animation.md).

## What works today

- `orgoxr validate FILE...` checks reaction definitions:
  - against `schema/reaction.schema.json`;
  - for chemical consistency: every heavy atom mapped, charge and hydrogen balance, bond changes matching the hints, CIP labels matching RDKit's labeler, arrows pointing at existing lone pairs, atoms and bonds.
- `orgoxr info FILE` prints the atom order (hydrogens get stable map numbers), stereocentres and steps.

## Setup

The **definition tools** (RDKit, no quantum chemistry) also run on Windows:

```bash
python -m venv pipeline/.venv
pipeline/.venv/Scripts/python -m pip install -e "./pipeline[dev]"
pipeline/.venv/Scripts/python -m pytest pipeline
pipeline/.venv/Scripts/orgoxr validate content/reactions/*.yaml
```

On Windows, Smart App Control can block RDKit's freshly installed DLLs the first time they load. A second run works.

The **compute stack** (xtb, tblite, Sella, pysisyphus, PySCF) runs in WSL2 Ubuntu (ADR-01). Create the environment from inside the repository:

```bash
conda env create -f pipeline/environment.yml
conda activate orgoxr
```

Exact versions get pinned into a lock file after spike S01 (#15).
