# schema

JSON Schemas for the contracts between the pipeline and the client:

- reaction definition: `reaction.schema.json`, `orgoxr.reaction/0.1.0`. Additive since: the optional `attack_angle` hint (26 Nov, for the carbonyl addition); an intermediate's optional `dihedrals` and the `dihedral` hint (3 Dec, for the conformation lessons); the step kind `static` (3 Dec, for the stereochemistry lessons); the modules R9, R10 and R11 in both schemas (14 Dec, sigmatropic, electrocyclic and 1,3-dipolar reactions, added beyond the catalog);
- lesson package manifest: `lesson.schema.json`, `orgoxr.lesson/1.0.0-draft.2`. Additive since: a step's optional `dihedral` (3 Dec, the dihedral a conformation step turns); the step kind `static`, with one frame, and the optional top-level `stereo` (3 Dec, for the stereochemistry lessons);
- electron density: `density.schema.json`, `orgoxr.density/0.2.0` (16 Dec), for the `density.json` that `orgoxr density` writes beside a package. 0.1.0 (14 Dec) had no schema, one field and its grids as base64 text;
- validator golden vectors (later);
- telemetry log (later).

See ADR-06 in [docs/plan/05-decisions.md](../docs/plan/05-decisions.md) and [master plan §11](../docs/plan/00-master-plan.md). The lesson package is described field by field in [docs/build/01-architecture.md §3](../docs/build/01-architecture.md#3-lesson-package-v1).

**Lesson schema versions.** This is the v1 draft. K reviews it from the client side, and it freezes as `1.0.0` at G1 (8 Nov). Until then, a breaking change bumps the draft number; after it, only additive changes are allowed.

- `1.0.0-draft.1` (29 Oct): package v1.
- `1.0.0-draft.2` (29 Oct): `depiction_2d` takes its full shape (`size`, nullable `coords`, `stereo`, `base_svg`), and the arrow `bulge` is described. No draft.1 package carried either.

**Checks.** `orgoxr validate` checks reaction definitions (files) and lesson packages (folders). CI runs it on `content/reactions/` and on the committed packages in `client/tests/fixtures/`.
