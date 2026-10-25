# Evaluation plan

Part of the [master plan](00-master-plan.md). It covers objective O6. The evaluation has two parts: a **technical evaluation** of the pipeline and the client, and a **usability study** with 10–15 students. Proposal §2.3 is the starting point.

Koç procedures, instruments and the calendar come from the evaluation theme of the [lit review](../lit-review/) (`evaluation_ethics_logistics.md`), as found on 25 Oct 2026.

> **Urgent — ethics timeline (§2).** IRB3 has two meetings left in 2026: Fri 6 Nov and Fri 4 Dec. The deadline for 6 Nov is Thu 29 Oct, a public holiday, so in practice it is probably **Wed 28 Oct before 13:00**. There is no retroactive approval, and pilots need approval too. Submitting in W3, as the proposal planned, leaves only the 4 Dec meeting with no room for revisions. The plan is a **fast-track submission this Wednesday**.

## 1. Technical evaluation

| Measure | Method | Target | Produced by | When |
|---|---|---|---|---|
| Pipeline coverage | Modules whose IRC or scan connects endpoints matching the definition's bond graphs | 8 of 8 | Pipeline report (`make report`) | W6 |
| TS validity | Exactly one imaginary frequency; its mode moves the forming and breaking bonds | All irc steps | Pipeline tests | W6 |
| Arrow accuracy | (a) Decomposition benchmark on ≥ 500 labelled steps from mech-USPTO-31K or PMechDB. (b) Automatic arrows vs an adjudicated instructor key: arrows drawn blind and independently, whole-step scoring modulo declared equivalent sets, reported before and after manual review | (a) ≥ 95% of steps. (b) n/N with 95% CI; proposal target ≥ 90% | Benchmark script; review sheet | W6 (b), W10 (a) |
| Density fidelity | Relative L1 error normalized by the valence electron count; isosurface distance at the displayed isovalues; raw electron count before and after renormalization; fit time | L1 and isosurface distance below the G2 thresholds; raw count reported against the proposal's < 1% target | Fitting report | W8–W9 |
| Validator correctness | Golden vectors and RDKit labels, in every implementation | All pass | CI parity suite | Continuous |
| Rendering performance | OVR Metrics Tool, 60 s scripted run per lesson: mean fps and p95 frame time, density off and on, at the closest viewing distance used | ≥ 72 fps; p95 ≤ 13.9 ms | Performance script logs | W7 (study build), W9 (RC) |
| Package size and load time | Size per lesson; time from launch to first frame on the Quest | Reported | Build script | W7 |
| Reproducibility | Rebuild from the same inputs → identical manifest hash | Identical | CI | W6 |

## 2. Ethics review: fast track

### 2.1 Facts

- **Route.** Koç's Committee on Human Research (CHR) pre-screens applications and routes them to a committee. Usability research goes to the Social and Human Sciences Ethics Committee (IRB3). Whether it could instead go to the biomedical committee (IRB2) is to be confirmed.
- **Submission.** E-mail to chr@ku.edu.tr, plus a wet-signed hard copy to the secretariat. No online portal was found.
- **Remaining 2026 IRB3 meetings:**
  - Fri 6 Nov. The deadline is Thu 29 Oct, which is Republic Day: the holiday starts Wed 28 Oct at 13:00, so the effective deadline is probably Wed 28 Oct before 13:00 (to confirm).
  - Fri 4 Dec, deadline Thu 26 Nov.
  - The 2027 dates are unverified.
- **Turnaround.**
  - Expedited (Level II) review usually takes 1–4 weeks.
  - Full (Level III) review goes to the monthly meeting and can take up to 8 weeks.
- **Rules.**
  - No retroactive approval, so **pilot sessions need approval as well**.
  - Student projects need approval, and the faculty advisor is primarily responsible.
  - Students may be participants only in exempt or minimal-risk research.
  - Participants under 18 need parental consent; we recruit 18+ only.
  - Recruitment must not use class time.
- **Required documents:**
  - the current IRB3 application form (EN v3.0, Feb 2026);
  - consent forms;
  - all instruments and interview questions;
  - signed CVs;
  - a research protocol;
  - CITI training certificates.

### 2.2 Why the timeline matters

The proposal submits in W3 (9–15 Nov), after the 29 Oct deadline. Only the 4 Dec meeting would then remain before the planned 7 Dec pilots. Any revision request would push approval into January, after the 8 Jan poster. Even the first draft of this plan, which moved submission to end of W2, misses the 6 Nov meeting.

### 2.3 Fast-track timeline

| When | Action | Who |
|---|---|---|
| **Mon 26 Oct, morning** | E-mail the CHR (draft in §5) with these questions:<br>– Is the study Level II or Level III?<br>– What is the effective deadline?<br>– Can the hard copy follow on Fri 30 Oct?<br>– IRB2 or IRB3?<br>– Which CITI modules are needed?<br>E-mail the advisor asking for a signature by Wed 28 Oct noon and for their CV. Contact Koç's Research Data / Data Privacy Coordinators | K (E in cc) |
| Mon 26 – Tue 27 Oct | **E:** CITI course; protocol (procedure, instruments, analysis); pre/post quiz items; interview guide. **K:** CITI course; information notice and the separate explicit-consent declarations (TR/EN); consent form; eligibility screening; recruitment text; IRB3 form | E + K |
| **Wed 28 Oct, before 13:00** | Signatures from the team and the advisor. E-mail the package to chr@ku.edu.tr. Deliver the hard copy to the secretariat, or on Fri 30 Oct if the CHR allows | K |
| Fri 6 Nov | IRB3 meeting (if Level III) | — |
| By Thu 26 Nov | Resubmission deadline if revisions are requested | K |
| Fri 4 Dec | Second IRB3 meeting | — |
| From Mon 7 Dec | Pilots, with approval in hand | K + E |

- **If the CHR says Level II (expedited, rolling):** submit as soon as the package is ready, and by Mon 2 Nov at the latest. Approval is then expected within 1–4 weeks.
- **If it is Level III and Wed 28 Oct cannot be met:** submit by Thu 26 Nov for the 4 Dec meeting. That leaves no room for revisions; see the contingency in risk R01.

## 3. Usability study

### 3.1 Questions (descriptive; no learning-gain claims)

| | Question |
|---|---|
| RQ1 | Can students complete the exercises on the Quest and on the web without help? |
| RQ2 | How usable (SUS) and how comfortable (SSQ/VRSQ) is each version? |
| RQ3 | Which exercise types cause difficulty (time, hints, attempts)? |
| RQ4 | How do students experience the link between the 3D model and the 2D drawing? (interview) |

### 3.2 Design

- **Conditions.** Within-subjects with two conditions: Quest 3 passthrough and desktop browser. Under ADR-02 option B these are the same app in two input modes.
- **Counterbalancing.** Full counterbalancing of platform order × exercise set gives **4 sequences**: Quest-A → Web-B, Quest-B → Web-A, Web-A → Quest-B, Web-B → Quest-A. Three participants per sequence gives n = 12. Participants 13–15 are spread across sequences.
- **No concurrent think-aloud during timed tasks.** Comments are collected after each block.
- **Matched exercise sets** (6 items, ~12 min each; final pairing after the pilots):

| Set A | Set B |
|---|---|
| EX-S01 R/S label | EX-S01 R/S label (another variant) |
| EX-S08 match the wedge-dash drawing | EX-S08 (variant) |
| EX-C04 match the Newman projection | EX-C04 (variant) |
| EX-R3-ANTI E2 anti-periplanar | EX-R3-ANTI (the other conformer) |
| EX-R1-APPROACH SN2 | EX-R8-APPROACH Bürgi–Dunitz |
| EX-R1-ARROWS SN2 arrows | EX-R1-PRODUCT SN2 product configuration |

### 3.3 Participants

- **Who.** 10–15 Koç University students (target 12), age 18+, who have taken or are taking CHEM 206/207.
- **Recruitment.** Only after approval, through the instructor and course channels, never in class time. Voluntary, no connection to grades.
- **Eligibility screening.** Based on Meta's Quest 3 health and safety warnings. Excluded:
  - any history of seizures or epilepsy;
  - pregnancy;
  - heart conditions;
  - binocular vision abnormalities;
  - psychiatric disorders;
  - implanted medical devices;
  - current infectious illness (reschedule instead);
  - optionally, severe motion-sickness susceptibility (Turkish MSSQ-Short).
- **Data minimization.** The screening records only "eligible: yes/no", never the individual conditions (§3.8).

### 3.4 Session (≈ 65 min; ≤ 20 min in the headset)

| Step | Minutes |
|---|---|
| Welcome; information notice; consent and explicit-consent declarations | 5 |
| Eligibility confirmation; background questions (study year, prior XR use) | 3 |
| SSQ baseline (16 items) | 2 |
| Pre-quiz (5 items, descriptive only) | 5 |
| Block 1: tutorial (3) + exercise set (12). FMS asked every ~5 min while in the headset | 15 |
| SUS + SSQ | 4 |
| Break | 3 |
| Block 2: tutorial (3) + exercise set (12). FMS while in the headset | 15 |
| SUS + SSQ | 4 |
| Post-quiz (5 items, parallel form) | 5 |
| Semi-structured interview (notes; audio only with separate consent) | 5–8 |
| Debrief | 2 |

### 3.5 Measures

| Measure | Details |
|---|---|
| Telemetry, per exercise | Completion, time, attempts, hints, and the final measured value (angle, dihedral, RMSD, pose). JSON Lines, pseudonymous code |
| SUS after each block | Turkish SUS-TR (Demirkol & Şeneler 2018; check its psychometrics before relying on it) or the English original. Each participant uses one language throughout |
| SSQ (16 items) at baseline and after each block | Turkish version Uğur 2025, used with its caveats. Scored as SSQ (N × 9.54, O × 7.58, D × 13.92; Total = raw-subscale sum × 3.74) **and** as VRSQ (Kim et al. 2018 item subset; Turkish validation Çetin 2024), which has better validity for consumer VR |
| FMS during headset use | Fast Motion Sickness Scale, 0–20, asked verbally about every 5 min. It drives the stopping rule |
| Interview | What helped, what confused, 3D vs 2D, comfort, the two versions compared |
| Pre/post quiz | 5 items each, parallel forms. Items adapted from published formats (e.g., the Reaction Coordinate Diagram Inventory for energy diagrams; arrow items in the style of Flynn & Featherstone), with permissions checked. Descriptive only |
| Optional | Raw NASA-TLX (no validated Turkish version found) — off by default |
| Dropped | Presence questionnaires (not validated for mixed reality). Spatial-ability tests (no validated Turkish versions found, 10–20 min each, weak predictor per the chemistry-education theme) |

### 3.6 Analysis

- **SUS.** Mean and 95% CI per condition, with the Sauro–Lewis grade.
  - 68 is the cross-study *average* (50th percentile), not a pass mark.
  - At n = 12, with the typical SD of 17.7, the CI is about ± 11 points. So "≥ 68" is a point-estimate target, reported together with its CI.
- **Completion rates.** Adjusted-Wald 95% CIs.
- **Times.** Geometric means with CIs (log scale).
- **Hints and attempts.** Medians.
- **SSQ / VRSQ.** Change from baseline, descriptive.
- **Stops.** Report the count. With 0 stops in 12 sessions, the 95% upper bound on the stop rate is still about 26%, so the report states that bound rather than "safe".
- **Order and set effects.** Shown descriptively by sequence.
- **No claims** about superiority, learning, safety or generalization.

### 3.7 Safety, hygiene and stopping rules

- **Setup.** Seated use, untethered headset, no artificial locomotion, ≥ 72 fps builds only.
- **Headset time.** ≤ 20 min per session. Meta's example for new users is at most 30 min followed by a 15-min break.
- **Stopping rules.** The participant may stop at any time. The facilitator stops the session when:
  - the participant reports nausea, dizziness or eye strain; or
  - FMS reaches the threshold set in the protocol (proposed ≥ 10 of 20; confirm with the advisor before submission).

  Stopped sessions are recorded and reported.
- **Hygiene.**
  - A wipeable silicone facial-interface cover, plus a disposable cover per participant.
  - Clean with non-alcohol wipes; Meta advises against alcohol on the facial interface. Lenses with a dry microfiber cloth only.
  - Adapt Moore et al. 2021, since no validated hygiene standard exists.

### 3.8 Ethics and data (KVKK)

- **Approval.** IRB3 (through the CHR) approves before any session, pilots included.
- **Separate texts.** KVKK Board decision 2026/347 (Official Gazette, 24 Mar 2026) requires:
  - an information notice (*aydınlatma metni*) kept separate from the explicit-consent text (*açık rıza*);
  - a separate declaration for each purpose: participation data including health-related questionnaire answers, and optional audio.
- **Special-category data.** Eligibility answers and symptom questionnaires (SSQ/VRSQ/FMS) count as health data under KVKK Art. 6(3), as amended by Law 7499, so explicit consent is required. Eligibility is recorded as yes/no only.
- **Pseudonymization.**
  - Participant codes. The key file is kept separately and remains personal data while it exists.
  - The key is destroyed on a fixed date after analysis. Periodic destruction intervals are at most 6 months.
- **Storage.**
  - Only Koç's institutional OneDrive or Google Workspace; not personal laptops or personal cloud accounts.
  - The repository contains no participant data.
  - Koç's Research Data and Data Privacy Coordinators are contacted before submission.
- **No recording.** The passthrough camera is not accessed or recorded. Interviews are audio-recorded only with separate consent.

### 3.9 Pilots and roles

- **Pilots.** 2–3 sessions from Mon 7 Dec, approval in hand. Changes are logged in `study/pilot-log.md`. Any change to the instruments after approval may need an amendment, so the pilots test the protocol, not new instruments.
- **Facilitator (K):** runs the script, handles consent, gives the instructions.
- **Observer / technician (E):** watches the device and logs, takes interview notes, handles hygiene between sessions.

## 4. Calendar facts

- **Koç Fall 2026.** Classes run 5 Oct 2026 – 8 Jan 2027, with additional class days 9–10 Jan. Finals are 11–22 Jan. 1 Jan is a public holiday; 31 Dec is not.
- **Study weeks.** W8–W9 (14–27 Dec) fall inside the teaching period. Students are on campus, but end-of-term load is high, so bookings are offered at flexible times, weekends included.
- **Course deadlines.** The poster event (Fri 8 Jan) is the last day of classes. The final report (Fri 15 Jan) falls in finals week.
- **Dates, not week numbers.** The protocol uses calendar dates, because the project's week 3 is teaching week 6.

## 5. Draft e-mail to the CHR

For the team to send, with the advisor in cc. Adjust before sending.

> **To:** chr@ku.edu.tr · **Cc:** Barış Akgün (advisor)
> **Subject:** Review route and deadline for a minimal-risk usability study (COMP 491)
>
> Dear CHR team,
>
> We are two senior computer-engineering students preparing an ethics application for our COMP 491 project, supervised by Barış Akgün. We plan a small usability study:
>
> - 10–15 Koç students aged 18+;
> - about 65 minutes per session;
> - seated use of a Meta Quest 3 mixed-reality headset for at most 20 minutes, and a desktop web application;
> - short questionnaires (SUS, SSQ) and an interview;
> - pseudonymized data, no video recording.
>
> Could you advise us on the following?
>
> 1. Would this study be reviewed by IRB3 at Level II (expedited) or Level III (full board)?
> 2. If it needs the 6 November meeting, is the submission deadline effectively Wednesday 28 October before 13:00, given the Republic Day holiday? Could the signed hard copy follow on Friday 30 October?
> 3. Which CITI modules do the student researchers and the advisor need?
> 4. We assume that 2–3 pilot sessions also require approval first — is that right?
>
> Thank you very much,
> Eyüp Ahmet Başaran and Kübra Rengin Çetin
