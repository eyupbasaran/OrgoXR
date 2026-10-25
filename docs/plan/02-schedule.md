# Schedule

Part of the [master plan](00-master-plan.md). Tasks and estimates come from the [WBS](01-wbs.md). The baseline follows the current leans:

- ADR-02 option B: one three.js/WebXR app;
- ADR-03: ASE + tblite + Sella.

Capacity assumption A1: 4 FD per person in W1–W9 and 3 FD in W10–W12; 1 FD ≈ 5 focused hours.

## 1. Calendar

| Week | Mon – Sun | Course events (proposal §2.6) | Plan gates | Notes |
|---|---|---|---|---|
| W1 | 26 Oct – 1 Nov | P1 progress meeting | **G0** Sun 1 Nov | 28 Oct afternoon and 29 Oct public holiday |
| W2 | 2 – 8 Nov | — | **G1** Sun 8 Nov | Ethics submission, scope freeze, ADR-02 decision |
| W3 | 9 – 15 Nov | P2 progress meeting | — | Density spikes start |
| W4 | 16 – 22 Nov | — | **G2** Sun 22 Nov | Density go/no-go |
| W5 | 23 – 29 Nov | P3 progress meeting | — | First exercise end to end |
| W6 | 30 Nov – 6 Dec | A mid-demo to advisor | **G3** Sun 6 Dec | All modules compiled; ethics approval expected |
| W7 | 7 – 13 Dec | — | **G4** Sun 13 Dec | Study build freeze; pilots |
| W8 | 14 – 20 Dec | P4 progress meeting | — | Study starts |
| W9 | 21 – 27 Dec | S demo day + poster draft | **G5** demo day | Study ends |
| W10 | 28 Dec – 3 Jan | — | — | 1 Jan holiday; overflow week |
| W11 | 4 – 10 Jan | E poster event, Fri 8 Jan | — | Final poster |
| W12 | 11 – 17 Jan | R final report, Fri 15 Jan | — | Final report, video, code |

Exact dates for progress meetings, the mid-demo and demo day are still to be confirmed (Q5).

## 2. Gantt chart

Critical tasks are highlighted (red in GitHub's renderer).

```mermaid
gantt
    title OrgoXR schedule, W1 starts Mon 26 Oct 2026
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section Gates and events
    G0 plan accepted and env works        :milestone, g0, 2026-11-01, 0d
    G1 vertical slice and scope freeze    :milestone, g1, 2026-11-08, 0d
    G2 density go or no-go                :milestone, g2, 2026-11-22, 0d
    A mid-demo W6 date TBC                :milestone, ma, 2026-12-02, 0d
    G3 all modules compiled               :milestone, g3, 2026-12-06, 0d
    G4 study build freeze                 :milestone, g4, 2026-12-13, 0d
    S demo day week of 21 Dec             :milestone, ms, 2026-12-21, 0d
    E poster event                        :milestone, me, 2027-01-08, 0d
    R final report due                    :milestone, mr, 2027-01-15, 0d

    section WP1 Management
    T1.1 Requirements and reaction list   :t11, 2026-10-26, 14d
    T1.2 Ethics fast track to Wed 28 Oct  :crit, t12, 2026-10-26, 3d
    Ethics review external IRB3           :crit, t12r, 2026-10-29, 37d
    IRB3 meeting 6 Nov                    :milestone, irb1, 2026-11-06, 0d
    IRB3 resubmission deadline 26 Nov     :milestone, irbr, 2026-11-26, 0d
    IRB3 meeting 4 Dec                    :milestone, irb2, 2026-12-04, 0d
    T1.3 Design documents                 :t13, 2026-10-26, 28d

    section WP2 Compiler
    T2.0 and T2.2.1 Env and SN2 spike     :crit, t22a, 2026-10-26, 14d
    T2.1 Structures and package writer    :t21, 2026-11-02, 7d
    T2.2.2-4 TS and IRC automation        :crit, t22b, 2026-11-09, 14d
    T2.3.2-3 Arrows and timing            :t23, 2026-10-26, 28d
    T2.3.4 Arrow review tool              :t234, 2026-11-16, 14d
    T2.4.2 Compile 8 modules              :crit, t242, 2026-11-16, 21d
    T2.4.3-4 Instructor review and docs   :crit, t243, 2026-11-30, 7d
    T2.4.5 Arrow benchmark                :t245, 2026-12-14, 21d

    section WP3 Client
    T3.1.1-2 Toolchain and WebXR spike S09 :crit, t31, 2026-10-26, 14d
    S07 Unity fallback check if needed    :t307, 2026-11-02, 7d
    T3.1.3-T3.2.2 Loader renderer scrubber :crit, t32, 2026-11-02, 14d
    T3.2.3-4 Arrows and 2D panel          :t323, 2026-11-16, 14d
    T3.3.1-2 Hand interaction             :crit, t33, 2026-11-16, 21d
    T3.3.3 Exercise UI flow               :crit, t333, 2026-11-23, 14d
    T3.3.5 Desktop mode web version       :crit, t335, 2026-11-30, 14d
    T3.4.1-3 Perf telemetry study build   :crit, t34, 2026-12-07, 7d
    T3.4.4 Polish to release candidate    :t344, 2026-12-14, 14d

    section WP4 Exercises
    T4.1 Validators and golden vectors    :t41, 2026-11-16, 21d
    T4.2 Variant generator and sets       :t42, 2026-11-23, 21d
    T4.3 Reaction exercises               :crit, t43, 2026-11-30, 14d
    T4.4.2 Public deployment              :t442, 2026-12-28, 7d

    section WP5 Density
    T5.0 Density fit spike S06            :t50, 2026-11-09, 14d
    T5.5 Fill-rate spike S08              :t55, 2026-11-09, 14d
    T5.1 Density on keyframes             :t51, 2026-11-23, 14d
    T5.2 Production fitter                :t52, 2026-12-07, 7d
    T5.3 Rendering in client              :t53, 2026-12-14, 14d
    T5.4 Validation                       :t54, 2026-12-14, 14d

    section WP6 Evaluation
    T6.0 Recruitment                      :t60, 2026-11-23, 14d
    T6.1 Pilots                           :crit, t61, 2026-12-07, 7d
    T6.2 Study sessions                   :crit, t62, 2026-12-14, 14d
    T6.3 Analysis                         :t63, 2026-12-14, 28d
    T6.4 Poster video and report          :t64, 2026-12-21, 26d
```

## 3. Weekly plan per person

FD per task in parentheses. Totals must not exceed the week's capacity.

| Week | E (Eyüp) | Σ E | K (Kübra) | Σ K |
|---|---|---|---|---|
| W1 | T1.1.1 (0.5) · T1.2.0 (0.5) · T1.2.2 (0.5) · T1.3.1 (0.5) · T1.4.1 (0.25) · T1.4.3 (0.25) · T2.0 (0.5) · T2.2.1 (1.0) | 4.0 | T1.1.2 (0.25) · T1.2.0 (0.5) · T1.2.1 (0.25) · T1.2.2 (0.75) · T1.2.3 (1.0) · T1.2.4 (0.25) · T1.3.1 (0.25) · T1.4.3 (0.25) · T3.1.1 (0.5) | 4.0 |
| W2 | T1.1.3 (0.25) · T1.1.4 (0.5) · T1.3.1 (0.25) · T1.4.1 (0.25) · T1.4.3 (0.25) · T1.5 (0.25) · T2.1.1 (0.25) · T2.1.2 (0.5) · T2.1.3 (0.5) · T2.2.1 (0.5) · T2.3.1 (0.25) · T2.3.2 (0.25) | 4.0 | T1.1.3 (0.25) · T1.3.2 (0.5) · T1.4.2 (0.25) · T1.4.3 (0.25) · T3.1.2 (1.75) · T3.1.3 (0.5) · S07 if needed (0.5) | 4.0 |
| W3 | T1.3.3 (0.5) · T1.4.3 (0.25) · T2.2.2 (1.0) · T2.2.3 (1.0) · T2.2.4 (0.5) · T2.3.2 (0.25) · T5.0 (0.5) | 4.0 | T1.3.3 (0.5) · T1.3.4 (0.5) · T1.4.3 (0.25) · T3.2.1 (1.0) · T3.2.2 (0.75) · T5.5 (1.0) | 4.0 |
| W4 | T1.4.3 (0.25) · T2.2.4 (0.75) · T2.3.2 (0.5) · T2.3.3 (0.25) · T2.4.2 (0.75) · T4.1.1 (0.5) · T5.0 (1.0) | 4.0 | T1.3.4 (0.5) · T1.3.5 (0.25) · T1.4.3 (0.25) · T2.3.4 (0.75) · T3.2.3 (0.75) · T3.3.1 (1.0) · T5.5 (0.5) | 4.0 |
| W5 | T1.4.3 (0.25) · T2.4.1 (0.5) · T2.4.2 (1.0) · T4.1.2 (0.75) · T4.1.3 (0.5) · T4.2.1 (0.5) · T5.1 (0.5) | 4.0 | T1.2.5 (0.25) · T1.4.3 (0.25) · T2.3.4 (0.75) · T3.2.4 (1.0) · T3.3.3 (1.0) · T3.3.4 (0.5) · T6.0 (0.25) | 4.0 |
| W6 | T1.4.3 (0.25) · T1.4.4 (0.5) · T2.4.2 (1.0) · T2.4.3 (0.5) · T2.4.4 (0.25) · T4.1.3 (0.5) · T4.2.1 (0.5) · T5.1 (0.5) | 4.0 | T1.2.5 (0.25) · T1.4.3 (0.25) · T1.4.4 (0.5) · T3.3.2 (1.25) · T3.3.3 (0.5) · T3.3.5 (0.5) · T4.3.1 (0.5) · T6.0 (0.25) | 4.0 |
| W7 | T1.4.3 (0.25) · T3.4.3 (0.25) · T4.2.2 (0.75) · T4.3.1 (0.25) · T4.3.2 (0.25) · T5.2 (1.5) · T6.1 (0.25) · *buffer (0.5)* | 4.0 | T1.4.3 (0.25) · T3.3.5 (0.75) · T3.4.1 (0.25) · T3.4.2 (0.25) · T3.4.3 (0.25) · T4.3.1 (0.5) · T4.3.2 (0.5) · T6.1 (0.5) · *buffer (0.75)* | 4.0 |
| W8 | T1.4.3 (0.25) · T3.4.1 (0.5) · T3.4.4 (0.5) · T5.4 (0.25) · T6.2 (1.5) · T6.3 (0.5) · *buffer (0.5)* | 4.0 | T1.4.3 (0.25) · T2.4.5 (0.5) · T3.2.5 (0.25) · T3.4.4 (0.5) · T5.3 (1.0) · T6.2 (1.5) | 4.0 |
| W9 | T1.4.3 (0.25) · T5.4 (0.25) · T6.2 (1.5) · T6.3 (0.5) · T6.4 (1.0) · *buffer (0.5)* | 4.0 | T1.4.3 (0.25) · T3.4.4 (0.5) · T5.3 (0.75) · T6.2 (1.5) · T6.4 (1.0) | 4.0 |
| W10 | T6.3 (1.0) · T6.4 (1.0) · *buffer (1.0)* | 3.0 | T2.4.5 (0.25) · T4.4.2 (0.5) · T6.3 (0.5) · T6.4 (0.5) · *buffer (1.25)* | 3.0 |
| W11 | T1.4.3 (0.25) · T6.3 (1.0) · T6.4 (1.75) | 3.0 | T1.4.3 (0.25) · T6.3 (0.5) · T6.4 (2.0) · *buffer (0.25)* | 3.0 |
| W12 | T1.4.3 (0.25) · T6.4 (2.5) · *buffer (0.25)* | 3.0 | T1.4.3 (0.25) · T6.4 (2.5) · *buffer (0.25)* | 3.0 |
| **Σ** | | **45.0** | | **45.0** |

Reading the table:

- **Buffer is now about 6% per person**: E 2.75 FD; K 2.5 FD, plus 0.5 if the Unity check S07 is not needed.
  - One client codebase raised it from the first draft's 2–5%, because the duplicated web version and the C# validators are gone.
  - The ethics fast track and CITI training in W1 then cost 0.5 FD of K's buffer, while E's stayed the same.
  - It is still below the 15–20% rule of thumb, and E has no slack before W7.
- **W1 is front-loaded with the ethics package** (Mon–Wed). The first spikes start in earnest on Fri 30 Oct and in W2, so G0 checks the submission, not spike results.
- **E's critical stretch is W1–W4:** environment, SN2 spike with two engines, automation, hard steps, density spike. Nothing in these weeks can move without delaying M2.2.
- **K's critical stretch is W5–W7:** exercise UI, arrow drawing, desktop mode and pilots before the study freeze. The 0.75 FD buffer in W7 sits right in front of G4 on purpose.
- **ADR-02 switch.** If G1 picks the Unity fallback (C), K loses about 1.75 FD of buffer ([WBS §7](01-wbs.md#7-delta-if-g1-picks-the-unity-fallback-adr-02-option-c)), and the web-subset cut applies at once.
- **W8–W9 combine the study with demo day.** Sessions are booked in two-hour blocks so development can continue in between.

## 4. Week 1, day by day

W1 starts tomorrow, so the first week is spelled out.

| Day | E | K | Together |
|---|---|---|---|
| Mon 26 Oct | Start the WSL2 install (needs admin + reboot) and let the conda environment build in the background (S01). CITI course (T1.2.0) | **Morning: e-mail the CHR and the advisor** ([draft](09-evaluation-plan.md#5-draft-e-mail-to-the-chr)). CITI course. Start the information notice, explicit-consent and consent texts (T1.2.3). Create the Meta developer account and organization; verification can take days | 45-min planning meeting: walk through this plan and answer Q1–Q11 |
| Tue 27 Oct | Protocol sections: procedure, instruments, analysis. Pre/post quiz items and interview guide (T1.2.2) | Finish the TR/EN forms, eligibility screening, recruitment text and the IRB3 form (T1.2.3) | Evening: read the whole package together; e-mail the CHEM instructor (S12) |
| **Wed 28 Oct, before 13:00** | Signatures | Signatures; e-mail to chr@ku.edu.tr; hard copy to the secretariat, or Fri 30 Oct if the CHR allows (T1.2.4) | **Submit D1.3.** Afternoon (holiday starts 13:00): accept plan v1 and create the repository (T1.4.1) |
| Thu 29 Oct | Holiday | Holiday | — |
| Fri 30 Oct | SN2 TS with ASE + tblite + Sella in ALPB water, plus the pysisyphus comparison (S02). Lesson package schema v0 (T1.3.1) | Node / Vite / three.js toolchain; first immersive-ar page in Quest Browser (T3.1.1, start of S09). Before developer mode works, serve over HTTPS on the LAN; WebXR needs no developer mode | — |
| Sat 31 Oct – Sun 1 Nov | SN2 IRC and bond orders; reaction catalog review for the instructor meeting | Review schema v0; prepare the S09 test scene | **G0 review** Sunday: status note and gate checklist ([verification plan §4](04-verification-plan.md#4-gates)) |

## 5. Tracking

- **Velocity**: FD of tasks completed ÷ FD planned, recorded every Sunday per person.
  - Below 0.8 for two weeks in a row, or a ★ task more than one week late, triggers the cut list (master plan §5).
- **Burn-up chart**: cumulative FD done against the plan, generated from the GitHub Projects board.
- **Gate reviews**: each gate gets a short note in `docs/status/` saying pass, pass with actions, or fail. A failed gate triggers re-planning.
