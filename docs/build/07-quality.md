# Quality

Part of the [build plan](README.md). It sets how we know the product works and looks right. Four kinds of checks run at different speeds:

- **Automated tests** on every PR.
- **Storyboards** on every lesson build.
- **On-device performance runs** every week.
- **A visual review** every Friday.

## 1. Automated tests (CI, every PR)

| Area | Test |
|---|---|
| Pipeline units | Definitions parse; atom maps survive embedding; CIP labels from 3D; bond-electron matrix → arrows on reference steps; alignment, smoothing and time map preserve endpoints and stay continuous |
| Correctness gates | The six gates in [02-reaction-pipeline.md §3](02-reaction-pipeline.md#3-correctness-gates) run on every built lesson. A failing gate fails the build |
| Golden lesson | A small SN2 lesson is rebuilt from cached path data and compared field by field with the committed golden copy. Numbers are compared within tolerance, structure exactly |
| Schema | Every package validates against `schema/lesson.schema.json` |
| Client units | Lesson decoding; `sample(t)` interpolation is continuous and exact at stored frames; time map; arrow windows; store updates |
| Validator parity | Golden vectors pass in Python and TypeScript |
| Desktop screenshots | Playwright opens the desktop mode with a fixed lesson, camera and time, and compares screenshots with a tolerance. This catches broken shaders, missing bonds and layout regressions. WebGL runs headless in CI. Built so far (14 Dec), without Playwright: `client/scripts/screenshots.mjs` opens every lesson in headless Chrome, fails on a lesson that does not start, draws no animation frame or throws, reports each frame's draw calls, and keeps the screenshots as a CI artifact; the comparison with stored images is not built |

## 2. Storyboards (every lesson build)

`orgoxr storyboard <lesson>` renders a contact sheet for each step through the desktop renderer: approach, 25%, TS, 75%, departure, plus the energy curve with arrow windows marked. The sheets are published as CI artifacts.

Built (14 Dec) as a page of the client rather than a command: a lesson's address with `?storyboard` (src/storyboard.ts). Publishing the sheets from CI, through a headless browser, is not built yet.

Storyboards are what the chemistry reviewer sees. They are also the quickest way to spot ugly frames, such as a clash, a bond seen end-on, an arrow behind an atom, or an unreadable view.

## 3. Performance (weekly on the Quest, and before every demo)

- **Script.** For every lesson, run a scripted 60-second sequence: play, scrub fast both ways, toggle the representations, density on/off where relevant. Record fps and frame times with OVR Metrics.
- **Pass.** No dropped frames at the chosen rate (ADR-17): the frame budget is 13.9 ms at 72 Hz and 11.1 ms at 90 Hz. p95 stays within the budget, and no single frame exceeds twice the budget.
- **Log.** Results go to `docs/status/perf-<date>.md`. A lesson that regresses goes on the next week's plan.
- **Soak test** before each demo: 20 minutes of continuous use, watching memory and stability.

## 4. Visual review (every Friday, 30 minutes, both)

1. Record a 30-second clip per lesson on the Quest (casting or recording) and on the desktop.
2. Check each clip against the [visual design checklist](03-visual-design.md) and the [quality bar](README.md#3-quality-bar).
3. File every issue as a GitHub issue labelled `visual`, with a screenshot. Fix the top three first next week.

## 5. Chemistry review

- **W2**: the SN2 storyboard and arrows go to the CHEM 206/207 instructor or a TA.
- **W6**: every module goes for review.
- Each reviewer comment becomes an issue labelled `chemistry`. The lesson stays out of the lesson list until the issue is closed.

## 6. Definition of done (any PR)

- Tests pass in CI.
- Client changes were checked on the Quest; fps noted in the PR.
- New or changed visuals have a screenshot or clip in the PR.
- The other team member reviewed it. The AI-assisted parts are logged in `docs/ai-usage.md`.
