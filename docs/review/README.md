# Arrow review

[`arrows.csv`](arrows.csv) is the arrow review sheet (FR-X07). It lists every curved-arrow set the lessons draw, so a chemist can judge them. `orgoxr review` writes it from the lesson definitions.

Each step with arrows has one row for the set its lesson draws (`drawn`). It then has one row for every other set the step's two intermediates allow (`alternative 1`, …). These are mostly a cyclic step drawn the other way round. The rows are found by the bond-electron bookkeeping of `analysis.arrows.derive`.

The `source` column says whether the drawn set is written in the definition or derived from the structures; a step whose structures allow only one set may leave its arrows out.

## How to judge

Open the sheet in a spreadsheet; it is UTF-8 with a byte-order mark, so the arrows and dashes show. In the `verdict` column of each row, write one of these words:

- `canonical`: the arrows you would teach;
- `accepted`: correct, but not how you would draw it, for example the other cyclic direction;
- `wrong`.

Write anything to change, in words, in `correction`. Leave a row's verdict empty to skip it.

Atoms are named by element and map number, as in the definitions and the client (O6, C2, Br3). A bond carries its order before the step (C1=C2). A sink that is a bond names the two atoms it joins.

## How to score

```
orgoxr review --score judged.csv
```

It counts the verdicts of the drawn sets and of the alternatives, and reports the share of drawn sets judged canonical. It lists every correction, and any verdict it does not know; an unknown verdict makes the command exit 1.

The judged sheet is also the instructor key that FR-P13 compares the derived arrows with.
