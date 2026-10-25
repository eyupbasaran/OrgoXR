# OrgoXR usability study: evaluation methods, participant safety and ethics, KVKK, and Koç University logistics (Quest 3 passthrough MR compared with a desktop web version, n = 10–15)

Research notes compiled 25 Oct 2026 for the study protocol and the Koç ethics application. Every factual statement has an inline source. Anything that could not be confirmed from an official or primary source is marked **unverified**, and my own calculations or judgements are kept in the "Inferences" subsections. Fetch notes: ku.edu.tr, research.ku.edu.tr, registrar.ku.edu.tr, kvkk.gov.tr and mevzuat.gov.tr were read directly on 25 Oct 2026. The ieee.org page blocks automated clients (HTTP 202), and uxpajournal.org (JUS) returned HTTP 404 to automated requests, so those two sites were checked only indirectly.

---

## Q1. Where does the SUS benchmark of 68 come from, how reliable is SUS at n ≈ 10–15, and is there a validated Turkish SUS?

### Takeaway
The "68" comes from Jeff Sauro's (MeasuringU) pooled SUS database: about 500 evaluations and more than 5,000 users. It is now the 50th percentile, and the middle of the "C" band, of the Sauro–Lewis curved grading scale. Bangor, Kortum & Miller supplied the adjective and "acceptability" anchors. With n ≈ 12 and a typical SUS SD of 17.7, the 95% CI of a mean is about ±11 points. The study can therefore say whether its point estimate reaches 68, but it cannot show that the mean is statistically above 68 unless the mean is roughly 80 or higher. A Turkish translation (SUS-TR; Demirkol & Şeneler, 2018) exists, but I could not get its full text, so its psychometric evidence is **unverified**.

### Cited Findings
- **Origin of the scale.** Brooke's chapter is "SUS: A 'Quick and Dirty' Usability Scale" in *Usability Evaluation In Industry* (CRC Press record; editors P. W. Jordan, B. Thomas, I. L. McClelland, B. Weerdmeester; 1996) — [Crossref record of chapter DOI 10.1201/9781498710411-35](https://doi.org/10.1201/9781498710411-35); [Crossref record of the book DOI 10.1201/9781498710411](https://doi.org/10.1201/9781498710411).
- **Scoring.** For odd items, subtract 1 from the response. For even items, subtract the response from 5. Sum the converted responses and multiply by 2.5, which gives a 0–100 score — [Sauro, "Measuring Usability with the System Usability Scale (SUS)", MeasuringU, 3 Feb 2011](https://measuringu.com/sus/).
- **The 68 benchmark.** "The average SUS score from all 500 studies is a 68," based on "data from over 5000 users across 500 different evaluations" — [Sauro 2011](https://measuringu.com/sus/).
- **Percentile interpretation.** A raw 74 converts to about the 70th percentile. A score above 80.3 is needed for an "A" (top 10%). A score of 68 earns a "C", and anything below 51 is an "F" (bottom 15%) — [Sauro 2011](https://measuringu.com/sus/).
- **Small samples.** "SUS can be used on very small sample sizes (as few as two users)," but small samples give imprecise estimates, so a confidence interval should be computed — [Sauro 2011](https://measuringu.com/sus/).
- **Sauro–Lewis curved grading scale (CGS).** The average (50th percentile) is 68, from "over 10,000 responses and hundreds of products." The bands are A+ 84.1–100 (96–100th pct), A 80.8–84.0, A− 78.9–80.7, B+ 77.2–78.8, B 74.1–77.1, B− 72.6–74.0, C+ 71.1–72.5, C 65.0–71.0 (41–59th pct), C− 62.7–64.9, D 51.7–62.6, F 25.1–51.6 and 0–25 — [Sauro, "5 Ways to Interpret a SUS Score", MeasuringU, 19 Sep 2018](https://measuringu.com/interpret-sus-score/).
- **Acceptability ranges (Bangor et al. 2008), as summarized by MeasuringU.** "Acceptable" is roughly above 70, "marginal" is 50–70, and "not acceptable" is below 50 — [Sauro 2018](https://measuringu.com/interpret-sus-score/).
- **Bangor, Kortum & Miller (2008).** The paper analysed "nearly 10 year's worth" of SUS data, found SUS "highly robust and versatile," proposed an adjective rating, and defined what counts as an acceptable score. Citation: *IJHCI* 24(6):574–594 — [DOI 10.1080/10447310802205776, abstract via OpenAlex](https://doi.org/10.1080/10447310802205776).
- **Adjective anchors (Bangor, Kortum & Miller 2009, *JUS* 4(3):114–123).** Secondary sources give Poor 35.7, OK 50.9, Good 71.4 and Excellent 85.5 — [table in a 2016 article reproducing the cut-offs](https://pmc.ncbi.nlm.nih.gov/articles/PMC5396958/table/T6). The original JUS PDF was not opened, and secondary summaries disagree on the "Best imaginable" value (**unverified**).
- **Review.** SUS is "the most widely used standardized questionnaire for the assessment of perceived usability" and has "proven to be quick but not 'dirty'" — [Lewis 2018, *IJHCI* 34(7):577–590, DOI 10.1080/10447318.2018.1455307](https://doi.org/10.1080/10447318.2018.1455307).
- **Precision and sample size.** The "best estimate of the typical standard deviation of the SUS" is 17.7, with estimates ranging from 16.8 to 22.5. At 95% confidence and 80% power, showing that a mean exceeds a benchmark requires n = 11 for a 15-point difference, n = 21 for 10 points, and n = 36 for 7.5 points (SD 17.7). With SD 20 the figures are 13, 27 and 46 — [Lewis & Sauro, "Sample Sizes for Comparing SUS to a Benchmark", MeasuringU, 1 Mar 2022](https://measuringu.com/sample-sizes-for-SUS-benchmark-tests).
- **Tullis & Stetson (2004), UPA conference (secondary account).** In Monte Carlo subsampling of five questionnaires on two websites, SUS discriminated reliably at the smallest sample sizes. At 6 users none of the questionnaires was particularly good, and SUS came out on top overall — [Jarrett, "SUS: a good enough usability questionnaire"](https://www.effortmark.co.uk/?p=2613). The often-quoted figure of "about 90% agreement at n = 12" is attributed inconsistently across secondary sources (**unverified**).
- **Turkish SUS (SUS-TR).** Demirkol, D., & Şeneler, Ç. (2018), "A Turkish translation of the system usability scale: The SUS-TR," *Uşak Üniversitesi Sosyal Bilimler Dergisi* 11(3):237–253. A secondary description says it was translated with Brooke's permission — [Istanbul University repository record (via search)](https://acikerisim.istanbul.edu.tr/xmlui/handle/20.500.12627/4007?show=full). The repository was unreachable when fetched directly, so the reliability and factor structure are **unverified**.
- **SUS-TR in use.** SUS-TR was given to 324 undergraduates to evaluate a Turkish student information system — [Demirkol et al., *Technology in Society* 62 (2020), RePEc record](https://ideas.repec.org/a/eee/teinso/v62y2020ics0160791x19305986.html). A related paper by the same authors is [Demirkol & Şeneler 2019, *Procedia Computer Science* 158:1033–1051, DOI 10.1016/j.procs.2019.09.145](https://doi.org/10.1016/j.procs.2019.09.145).
- **Other Turkish usability instruments.** These are separate questionnaires, not SUS. One is a Turkish SUPR-Q adaptation (n = 120) — [BAU repository record](https://acikerisim.bahcesehir.edu.tr/entities/publication/8e3b77d0-a4be-4ed0-a1b4-8d910fd1fcc6/full). Search results also mention the T-CSUQ (Erdinç & Lewis 2013, *IJHCI*), but its DOI and details were not verified.
- **Turkish VR-specific usability scale (in progress).** A Turkish validity and reliability study of a VR usability questionnaire abbreviated "VRSUQ" is registered as NCT07247747; the expansion of the acronym was not verified — [ClinicalTrials.gov](https://clinicaltrials.gov/study/NCT07247747).

### Inferences
- **Expected precision (my calculation; t-based 95% CI, SD 17.7).** The half-widths are ±12.7 at n = 10, ±11.2 at n = 12, ±10.2 at n = 14 and ±9.8 at n = 15. With SD 20 they are ±14.3, ±12.7, ±11.5 and ±11.1. For example, a Quest-version mean of 72 at n = 12 has a 95% CI of about 61–83, which spans the curved-scale grades D to A.
- **Rewording the success target.** "SUS mean ≥ 68" should be written as a descriptive target on the point estimate. Report it with the 95% CI, the SD, a dot plot of individual scores, and the number of participants scoring ≥ 68. The write-up should not say "above industry average" unless the lower CI bound exceeds 68.
- **Comparing the two platforms.** At n = 12, only differences of about 15 points or more would be distinguishable. Smaller Quest-versus-web differences should be reported as descriptive.
- **Administration.** Give SUS once per platform, immediately after that block. Keep the questionnaire language identical for all participants and both platforms: either the original English or SUS-TR with the caveat above. Bangor's adjective item can be added after each SUS for easier interpretation; it costs about 10 s (my estimate).

### Gaps
- The SUS-TR full text (Cronbach's α, factor analysis, sample) could not be accessed.
- The original Tullis & Stetson (2004) paper and the Bangor et al. (2009) JUS PDF were not read; uxpajournal.org returned 404 to automated requests.
- The two-factor "usable/learnable" structure of SUS (Lewis & Sauro 2009, [DOI 10.1007/978-3-642-02806-9_12](https://doi.org/10.1007/978-3-642-02806-9_12)) and later reinterpretations were not reviewed.
- No source was found confirming Koç's language of instruction, which matters for choosing English or Turkish instruments; this needs checking.

---

## Q2. How is the SSQ scored, what are its known problems with head-mounted displays, and when are the VRSQ or pre/post SSQ administrations preferable?

### Takeaway
The SSQ has 16 symptoms, each rated 0–3. They feed three overlapping subscales, which are multiplied by fixed weights: N × 9.54, O × 7.58, D × 13.92, and Total = (N_raw + O_raw + D_raw) × 3.74. Its interpretation bands were calibrated on military aviators. It produces coarse, non-uniform score steps, its formula is often mis-applied, it assumes a symptom-free baseline that rarely holds, and taking a pre-test can itself inflate post-test reports. The VRSQ has 9 SSQ items and two factors (oculomotor, disorientation). It showed better validity than the SSQ in consumer HMD VR (Sevinc & Berkman 2020), and a Turkish version has been validated (Çetin et al. 2024); a Turkish SSQ also exists (Uğur et al. 2025). The most defensible plan is to give the full 16-item SSQ before exposure and after each block, score both the SSQ (original formulas) and the VRSQ from the same responses, report raw scores, subscales and totals, and use a single-item verbal rating (FMS) during headset use for monitoring and the stop rule.

### Cited Findings
- **Citation.** Kennedy, Lane, Berbaum & Lilienthal (1993), "Simulator Sickness Questionnaire: An Enhanced Method for Quantifying Simulator Sickness," *The International Journal of Aviation Psychology* 3(3):203–220 — [DOI 10.1207/s15327108ijap0303_3 (Crossref)](https://doi.org/10.1207/s15327108ijap0303_3).
- **Scoring.** Participants rate 16 symptoms from 0 (none) to 3 (severe) after exposure. N = [1] × 9.54, O = [2] × 7.58, D = [3] × 13.92, and TS = ([1] + [2] + [3]) × 3.74. The brackets in the total-score formula are missing from the original paper, and a literal reading of the original gives distorted totals — [Bimberg, Weissker & Kulik 2020, IEEE VRW, pp. 464–467 (PDF)](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf); [DOI 10.1109/VRW50115.2020.00098](https://doi.org/10.1109/VRW50115.2020.00098).
- **Interpretation bands and their origin.** Bands derived from military-pilot data are negligible (< 5), minimal (5–10), significant (10–15), concerning (15–20), and above 20 a "bad" simulator (Stanney et al.). College students in virtual environments scored considerably higher than aviators, so these bands are questionable for general samples. Bimberg et al. also note that the maximum possible total is 235.62 — [Bimberg et al. 2020](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf).
- **Other problems Bimberg et al. list.**
  - Non-uniform discretization: subscales move in steps of 9.54, 7.58 or 13.92, and four symptoms count in two subscales, giving 7.48-point steps in the total.
  - Missing baselines: the SSQ assumes participants are in their "usual state of fitness."
  - Subjective ratings and unclear terms such as "stomach awareness" or "vertigo."
  - Divergent scoring variants in published work, for example multiplying already-weighted subscales by 3.74, or not weighting at all.
  - Inconsistent reporting.
  - Source: [Bimberg et al. 2020](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf).
- **Bimberg et al.'s recommendations.**
  - Use the original formulas, including the brackets, and state and justify any deviation.
  - Administer the SSQ both before and after exposure, especially in within-subjects studies. Difference scores help, but a post score below the pre score is hard to interpret, so frame the goal as showing "no negative" effect.
  - Do not automatically treat totals above 20 as evidence of a bad system.
  - Report means, medians and SDs for every subscale and the total, even when tests are non-significant.
  - If a detailed symptom profile is not needed, consider single-item measures such as the Fast Motion Sickness Scale or the Misery Scale.
  - Source: [Bimberg et al. 2020](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf).
- **Cybersickness has a different profile.** Across eight VE experiments, disorientation symptoms predominated and oculomotor symptoms were least common, the reverse of simulators, and total severity was about three times that of simulator sickness — [Stanney, Kennedy & Drexler 1997, DOI 10.1177/107118139704100292 (abstract via OpenAlex)](https://doi.org/10.1177/107118139704100292).
- **Demand characteristics of a pre-test.** Post-immersion sickness reports were "much greater when both pre and postquestionnaires are given than when only a posttest questionnaire is used" — [Young, Adelstein & Ellis 2007, *IEEE TVCG* 13(3):422–428, DOI 10.1109/TVCG.2007.1029 (abstract via OpenAlex)](https://doi.org/10.1109/TVCG.2007.1029).
- **Baselines are rarely zero.** Only 3 of 93 participants (3.2%) had a zero baseline SSQ. The mean raw total was 9.66 ± 7.11 (median 8), and 73.1% scored above 20, which older thresholds would classify as "bad" before any exposure. The authors recommend pre-exposure testing and mention Bouchard's unweighted scoring — [Brown, Spronck & Powell 2022, *Frontiers in Virtual Reality* 3, DOI 10.3389/frvir.2022.945800](https://www.frontiersin.org/journals/virtual-reality/articles/10.3389/frvir.2022.945800/full).
- **Meta-analysis of HMD studies.** The review covered 55 articles and 3,016 participants. The pooled total SSQ mean was 28.00 (95% CI 24.66–31.35), and gaming content was highest at 34.26. Locomotion, visual stimulation and exposure time influenced sickness profiles. Older samples scored lower, and no sex differences were found — [Saredakis et al. 2020, *Frontiers in Human Neuroscience* 14, DOI 10.3389/fnhum.2020.00096](https://doi.org/10.3389/fnhum.2020.00096).
- **SSQ compared with its variants in consumer VR.** In a within-subjects study (7 VEs, 32 participants, 9 sessions, 288 responses to the 16-item SSQ), the VRSQ and CSQ proved valid, reliable, and sensitive to translational and rotational movement. They gave better validity indicators than the SSQ and the French-derived FSSQ. The authors caution that both newer scales were developed on small samples — [Sevinc & Berkman 2020, *Applied Ergonomics* 82:102958, DOI 10.1016/j.apergo.2019.102958](https://doi.org/10.1016/j.apergo.2019.102958).
- **VRSQ development.** 24 users performed target-selection tasks in VR. The SSQ was given after each task, task order followed a Latin square, and the SSQ was revised into the VRSQ — [Kim, Park, Choi & Choe 2018, *Applied Ergonomics* 69:66–73 (PubMed 29477332)](https://pubmed.ncbi.nlm.nih.gov/29477332/); [DOI 10.1016/j.apergo.2017.12.016](https://doi.org/10.1016/j.apergo.2017.12.016).
- **VRSQ structure (secondary sources).** It has 9 items: 4 oculomotor and 5 disorientation, each rated 0–3. Subscale scores are obtained from the item scores, and the total is the mean of the two subscales — [Garrido et al. 2022, *Virtual Reality* 26(4):1347–1371, DOI 10.1007/s10055-022-00636-4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8886867/).
- **VRSQ formula as reported by one secondary source.** Oculomotor = (sum of the 4 items / 12) × 100; Disorientation = (sum of the 5 items / 15) × 100; Total = the mean of the two — [arXiv 2609.15867, via search summary](https://arxiv.org/pdf/2609.15867). This was not checked against Kim et al.'s full text (**unverified**).
- **Newer alternative.** SSQ and VRSQ "suffer from important limitations"; the CSQ-VR showed "substantially better internal consistency" (39 participants, three VR rides) — [Kourtesis et al. 2023, arXiv:2301.12591; published in *Virtual Worlds*, DOI 10.3390/virtualworlds2010002](https://arxiv.org/abs/2301.12591).
- **Fast Motion Sickness Scale (FMS).** It is a verbal 0–20 rating, from "no sickness at all" to "frank sickness," collected every minute during exposure. It correlated r = .785 with the SSQ total and r = .828 with the nausea subscale, with no expectancy effects — [Keshavarz & Hecht 2011, *Human Factors* 53(4):415–426 (PubMed 21901938)](https://pubmed.ncbi.nlm.nih.gov/21901938/).
- **Turkish SSQ.** Uğur, Kurter, Aydın & Konukseven (2025), "Novel Approach to the Simulator Sickness Questionnaire," *J Audiol Otol* 29(1):57–63.
  - Sample and provocation: 160 healthy adults aged 18–45, exposed to a Samsung Gear VR roller coaster for 160 s, with online pre/post administration.
  - Results: α = .854; exploratory factor analysis gave three factors explaining 52.6% of variance; CFA gave NFI .820 and CFI .880, below the conventional .90.
  - Caveats: items 1 and 7 did not cluster cleanly, and the paper proposes modified scoring (a maximum of 48 or 42) that differs from Kennedy's.
  - Source: [PMC11824521](https://pmc.ncbi.nlm.nih.gov/articles/PMC11824521/); [DOI 10.7874/jao.2024.00444](https://doi.org/10.7874/jao.2024.00444).
- **Turkish VRSQ.** Çetin, Zengin & Köse (2024), "Reliability and Validity of the Turkish Version of Virtual Reality Sickness Questionnaire: Methodological Study," *Türkiye Klinikleri J Health Sci* 9(1):108–117 — [DOI 10.5336/healthsci.2023-99370 (Crossref)](https://doi.org/10.5336/healthsci.2023-99370). Participants were 100 adults aged 18–30 who had 20 minutes of VR. The VRSQ and the Graybiel scale were given before VR and 1, 10, 20 and 60 minutes after — [journal page (search summary)](https://turkiyeklinikleri.com/article/en-reliability-and-validity-of-the-turkish-version-of-virtual-reality-sickness-questionnaire-methodological-study-106029.html). The reliability coefficients were not retrieved because the page returns 403 (**unverified**).
- **Turkish CSQ-VR (in progress).** A validation study is registered as NCT07247773 with status "recruiting" (target n = 42) — [MedPath listing](https://trial.medpath.com/clinical-trial/a2d91cc666d10e41/nct07247773-turkish-validity-reliability-cybersickness-virtual-reality-questionnaire).

### Inferences
- **One questionnaire, two scores.** The VRSQ was derived from SSQ items (Kim et al.), and Sevinc & Berkman scored the SSQ variants from 16-item SSQ responses. Administering the full 16-item SSQ therefore lets the team report both SSQ (Kennedy weights, with brackets) and VRSQ scores at no extra participant time. VRSQ items must be mapped from the original paper before analysis.
- **Recommended timing.**
  - SSQ-0 at session start (baseline).
  - SSQ-1 immediately after block 1.
  - SSQ-2 after block 2.
  - SSQ-1 doubles as the baseline for block 2. The desktop block also yields a non-HMD symptom trajectory, which helps separate HMD effects from fatigue or test-taking effects.
  - The demand-characteristics risk (Young et al.) should be acknowledged as a limitation, not avoided by dropping the baseline, which is the Bimberg and Brown recommendation.
- **Reporting.** Report raw sums and weighted subscale and total scores (mean, median, SD, range) per time point and per order group. Avoid the 5/10/15/20 bands as verdicts, or present them only with Bimberg's caveat.
- **Stop rule.** The participant may stop at any time without giving a reason. The experimenter stops the block on any symptom from Meta's stop list (see Q5) or if the FMS rating, taken every 2–3 minutes in the headset, reaches a pre-set value. No validated FMS cut-off exists, so the threshold, for example 10 of 20, is a protocol choice the team must justify. This is my suggestion, not a literature standard.
- **Expected sickness levels.** A seated, locomotion-free passthrough task capped at 20 minutes should plausibly sit below the meta-analytic mean in Saredakis et al., which is dominated by content with locomotion and gaming. This is an expectation, not evidence, and it should not be promised in the application.
- **Scale versions.** If Turkish versions are used, the Turkish VRSQ (Çetin et al.) is the cleaner choice for VRSQ scoring. The Turkish SSQ (Uğur et al.) uses modified scoring and only partly reproduced the original factor structure, so it should be scored with Kennedy's formulas for comparability, and that choice should be noted.

### Gaps
- Kim et al. (2018) full text was not accessed, so the exact item-to-subscale mapping and the VRSQ formula come from secondary sources.
- No validated cut-offs for the VRSQ or FMS were found.
- No Turkish validation of the FMS was found; this was not searched in depth.
- The Çetin et al. (2024) reliability results and the Uğur et al. CFA details beyond the PMC summary were not verified.

---

## Q3. Which additional instruments are worth their time cost (MSSQ, raw NASA-TLX, presence, spatial ability)? Scoring, norms, availability and Turkish versions

### Takeaway
For a 10–15 person usability study with a 20-minute headset cap, the evidence supports a lean battery: SSQ (also scored as VRSQ), SUS, task metrics, an interview, and optionally the raw NASA-TLX.
- The MSSQ-Short has a validated Turkish version and published norms, but it predicts sickness only modestly and counts as health data. If used, use it descriptively, not as a hard exclusion criterion.
- Presence questionnaires were not validated for mixed reality, and presence does not imply learning. Treat presence as exploratory or drop it.
- The PSVT:R (20 minutes) and the MRT are relevant to organic chemistry but expensive in time, and n is too small for moderation analysis. Neither has a validated Turkish version, though a Turkish translation of the MRT text exists.

### Cited Findings
**Instrument summary.** Time costs marked "est." are my estimates, not sourced figures.

| Instrument | Items / scoring | Time | Norms / benchmarks | Availability | Turkish version |
|---|---|---|---|---|---|
| SUS | 10 items, 0–100 ([Sauro 2011](https://measuringu.com/sus/)) | est. 1–2 min | Mean 68, 50th percentile ([Sauro 2018](https://measuringu.com/interpret-sus-score/)) | Published chapter; licensing terms not checked | SUS-TR exists; psychometrics unverified (Q1) |
| SSQ | 16 items, 0–3; N/O/D weights; Total × 3.74 ([Bimberg 2020](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf)) | est. 2–3 min | Pooled HMD mean 28.00 ([Saredakis 2020](https://doi.org/10.3389/fnhum.2020.00096)); military-derived bands questionable | Published | Uğur et al. 2025 ([PMC11824521](https://pmc.ncbi.nlm.nih.gov/articles/PMC11824521/)) |
| VRSQ | 9 SSQ items, 2 factors, 0–3 ([Garrido 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8886867/); [Kim 2018](https://pubmed.ncbi.nlm.nih.gov/29477332/)) | est. 1 min, or derived from the SSQ | No established cut-offs | Published | Çetin et al. 2024 ([DOI](https://doi.org/10.5336/healthsci.2023-99370)) |
| FMS | Single verbal item, 0–20 ([Keshavarz & Hecht 2011](https://pubmed.ncbi.nlm.nih.gov/21901938/)) | est. seconds per rating | r = .785 with SSQ total | Published | None found |
| MSSQ-Short | 18 items, childhood and adulthood parts ([Ugur et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8996090/)) | est. ~5 min (unverified) | Original 12.9 ± 9.9; Turkish 13.8 ± 12.9 ([Ugur 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8996090/)) | Published; also listed as a PsycTESTS record ([DOI 10.1037/t11665-000](https://doi.org/10.1037/t11665-000)) | Ugur et al. 2022 (VR-expanded version also available) |
| Raw NASA-TLX | 6 subscales; raw version is unweighted (full text not verified) ([Hart 2006](https://doi.org/10.1177/154193120605000909)) | est. 1–2 min | Context-dependent | Published by NASA; licensing not checked | No validated adaptation found |
| IPQ (presence) | 14 items ([igroup.org](https://www.igroup.org/pq/ipq/download.php)) | est. 2–3 min | — | Item tables and ready-to-use documents downloadable from igroup.org | Not listed (DE, EN, NL, FR, JA only) |
| Witmer–Singer PQ | [Witmer & Singer 1998](https://doi.org/10.1162/105474698565686) | est. 5+ min | — | Published | 2019 Turkish adaptation, five-factor structure ([TR Dizin](https://search.trdizin.gov.tr/yayin/detay/295107)) |
| Revised PSVT:R | 2 practice + 30 test items ([SILC](https://www.spatiallearning.org/tools/revised-purdue-spatial-visualization-test-revised-psvtr-visualization-of-rotations)) | 20 min standard limit ([Wikipedia, secondary](https://en.wikipedia.org/wiki/Purdue_Spatial_Visualization_Test:_Visualization_of_Rotations)) | Engineering-student data (Maeda & Yoon) | Request via SILC Qualtrics form | None found |
| Redrawn MRT (MRT-A) | 24-item version ([SILC](https://www.spatiallearning.org/tools/vandenberg-kuse-mental-rotation-test-redrawn-version)) | Unverified | — | Free; faculty and graduate students only | Turkish translation of the test text, accuracy not guaranteed |

**MSSQ**
- **Revised MSSQ (Golding 1998).** Norms from 148 subjects were almost identical to the original version. Cronbach's α = 0.86, the Part A (child) to Part B (adult) correlation was r = 0.65, and predictive validity for laboratory motion tolerance averaged r = 0.45. Migraine contributed to the link between the MSSQ and non-motion nausea — [Golding 1998, *Brain Res Bull* 47(5):507–516 (PubMed 10052582)](https://pubmed.ncbi.nlm.nih.gov/10052582/).
- **Short form.** Golding (2006), "Predicting individual differences in motion sickness susceptibility by questionnaire," *Personality and Individual Differences* 41(2):237–248 — [DOI 10.1016/j.paid.2006.01.012](https://doi.org/10.1016/j.paid.2006.01.012).
- **Turkish MSSQ-Short.** Ugur, Konukseven, Topdag, Cakmakci & Topdag (2022), *J Audiol Otol* 26(2):76–82.
  - Sample: 297 people aged 18–45.
  - Reliability: α = 0.935 without the VR items and 0.912 with them.
  - Norms: original 12.9 ± 9.9; Turkish without VR items 13.8 ± 12.9; Turkish with VR items 15.1 ± 13.9.
  - Caveat: the form without VR items was not separately validated.
  - Source: [PMC8996090](https://pmc.ncbi.nlm.nih.gov/articles/PMC8996090/); [DOI 10.7874/jao.2021.00577](https://doi.org/10.7874/jao.2021.00577).
- **Visually induced susceptibility.** Golding, Rafiq & Keshavarz (2021), "Predicting Individual Susceptibility to Visually Induced Motion Sickness by Questionnaire," *Frontiers in Virtual Reality* 2 — [DOI 10.3389/frvir.2021.576871 (Crossref)](https://doi.org/10.3389/frvir.2021.576871). A Turkish VIMSSQ (49 subjects, α = 0.843) was reported by Ugur (2024) in *J Audiol Otol* — [EJAO (search summary)](https://ejao.org/journal/view.php?number=842). Details are **unverified**.

**NASA-TLX**
- **What Hart 2006 covers.** NASA-TLX is "a multi-dimensional scale designed to obtain workload estimates... while they are performing a task or immediately afterwards." The 2006 survey covered 550 studies, and use "has spread far beyond its original... language (English)" — [Hart 2006, *Proc. HFES* 50(9):904–908, DOI 10.1177/154193120605000909](https://doi.org/10.1177/154193120605000909). The NASA PDF (humansystems.arc.nasa.gov) refused the connection, so the paper's statements about the raw TLX were **not verified**.
- **Turkish version.** No validated Turkish adaptation was found. Turkish researchers do use the scale, for example a 2025 PLOS ONE DEMATEL study by Gazi University and TÜBİTAK authors — [PMC11968110](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11968110/).

**Presence**
- **IPQ.** The IPQ was "constructed using a large pool of items and two survey waves with approximately 500 participants" and has 14 items. It is available in German, English, Dutch, French and Japanese; copyright is held by Schubert, Regenbrecht and Friedmann — [igroup.org IPQ download page](https://www.igroup.org/pq/ipq/download.php). Original paper: [Schubert, Friedmann & Regenbrecht 2001, *Presence* 10(3):266–281, DOI 10.1162/105474601300343603](https://doi.org/10.1162/105474601300343603).
- **Turkish PQ adaptation (2019).** The Turkish adaptation of the Witmer, Jerome & Singer (2005) PQ had 431 participants. It produced a five-factor structure (41.197% of variance) with reliability .844 (vol. 9, issue 1, pp. 169–188) — [TR Dizin record (search summary)](https://search.trdizin.gov.tr/yayin/detay/295107). The journal name and authors were not retrieved (**unverified**).
- **Presence measurement in MR.** An analysis of more than 320 MR studies found questionnaires dominant. Measures "not validated in MR or custom questionnaires" are commonplace, which limits comparability — [Tran, Langlotz & Regenbrecht 2024, CHI, DOI 10.1145/3613904.3642383](https://doi.org/10.1145/3613904.3642383).
- **Presence is not learning.** With 52 students, HMD VR raised presence (d = 1.30) but students learned less (d = 0.80), and EEG cognitive load was higher (d = 0.59) than on a desktop — [Makransky, Terkildsen & Mayer 2019, *Learning and Instruction* 60:225–236, DOI 10.1016/j.learninstruc.2017.12.007](https://doi.org/10.1016/j.learninstruc.2017.12.007).

**Spatial ability**
- **Relevance to chemistry.** Harle & Towns, "A Review of Spatial Ability Literature, Its Connection to Chemistry, and Implications for Instruction," *J. Chem. Educ.* 88(3):351–360 — [DOI 10.1021/ed900003n](https://doi.org/10.1021/ed900003n).
- **Revised PSVT:R (Yoon 2011).** The test measures 3-D mental rotation for ages 13 and over. It has 2 practice items and 30 test items (13 symmetrical and 17 asymmetrical figures), ordered from easy to difficult using IRT. Researchers request it through a Qualtrics form — [SILC page](https://www.spatiallearning.org/tools/revised-purdue-spatial-visualization-test-revised-psvtr-visualization-of-rotations). Related meta-analysis: [Maeda & Yoon 2013, *Educ Psychol Rev* 25:69–94, DOI 10.1007/s10648-012-9215-x](https://doi.org/10.1007/s10648-012-9215-x). The standard limit is 30 items in 20 minutes — [Wikipedia (secondary)](https://en.wikipedia.org/wiki/Purdue_Spatial_Visualization_Test:_Visualization_of_Rotations).
- **Redrawn Vandenberg & Kuse MRT (Peters et al. 1995).**
  - Versions: MRT-A (basic), MRT-B (alternate), MRT-C (hard) and MRT-D. A 24-item version is supplied.
  - Terms: copyrighted, free of cost, subject to conditions of use, and provided "only to Faculty and Graduate students." Contact Peters or Laeng.
  - Languages: available in Turkish, among others; translation accuracy is not guaranteed.
  - Source: [SILC page](https://www.spatiallearning.org/tools/vandenberg-kuse-mental-rotation-test-redrawn-version); [Peters et al. 1995, *Brain and Cognition* 28(1):39–58, DOI 10.1006/brcg.1995.1032](https://doi.org/10.1006/brcg.1995.1032); original [Vandenberg & Kuse 1978, DOI 10.2466/pms.1978.47.2.599](https://doi.org/10.2466/pms.1978.47.2.599).

### Inferences
- **MSSQ.** Use it, if at all, as a descriptive covariate. Its predictive validity is modest (r ≈ 0.45), and excluding high scorers would bias a 12-person sample. Because it asks about a sickness history, it is arguably health data under KVKK Art. 6 (see Q6). Dropping it removes one special-category data item.
- **Raw NASA-TLX.** Optional. If included, give it after each block next to the SUS and report it descriptively.
- **Presence.** Leave it out of the core battery: it is not validated for passthrough MR, the IPQ has no Turkish version, and it is off-goal for a usability study. If the team wants it, use a few IPQ spatial-presence items labelled exploratory, and do not link it to learning claims (Makransky et al.).
- **Spatial ability.** Do not include it in the main session. If it matters for the poster, give the MRT-A (requested by the faculty advisor, since only faculty and graduate students may request it) as an optional, separately scheduled descriptive measure.
- **Session length.** Adding the PSVT:R (20 min) plus presence and TLX could push the session past about 100 minutes (my estimate). That length invites fatigue and adds dropout risk during the end-of-term period.

### Gaps
- Administration times for the MSSQ-Short and MRT-A were not verified.
- RTLX-versus-weighted TLX evidence was not checked because the NASA PDF was unreachable.
- Licensing terms and fees for the Revised PSVT:R were not found.
- No Turkish validation of the PSVT:R, MRT, IPQ or NASA-TLX was found.

---

## Q4. What is a sound design for comparing Quest 3 and desktop with 10–15 participants, and how should results be reported without overclaiming?

### Takeaway
Use a within-subjects, counterbalanced design (AB/BA) with a target of 12 completers, a common CHI sample size. Pair the platform order with two isomorphic exercise sets, crossed into four sequences, so that content learned in block 1 does not simply carry into block 2. Add a break and a re-baseline between blocks.
- **Metrics.** Define completion, time from app logs, hints and errors per exercise type before data collection.
- **Reporting.** Report descriptively: adjusted-Wald CIs for completion, geometric means for times, means with CIs for SUS, and every result split by order.
- **Think-aloud.** Concurrent think-aloud lengthens tasks and alters behaviour, so do not use it during timed exercises.
- **Claims.** Make no claims of superiority, learning gains, generalisation or safety.

### Cited Findings
- **Typical sample sizes.** Among CHI 2014 papers, "the most common sample size is 12," and sample size varies with setting and method — [Caine 2016, CHI, DOI 10.1145/2858036.2858498 (abstract via OpenAlex)](https://doi.org/10.1145/2858036.2858498).
- **Problem discovery.** In 60 users, random sets of 5 found between 55% and 99% of problems. With 10 users the lowest share found rose to 80%, and with 20 users to 95% — [Faulkner 2003, *Behav Res Methods Instrum Comput* 35(3):379–383 (PubMed 14587545)](https://pubmed.ncbi.nlm.nih.gov/14587545/). See also [Hwang & Salvendy 2010, "Number of people required for usability evaluation: the 10±2 rule," *CACM* 53(5):130–133](https://doi.org/10.1145/1735223.1735255), [Nielsen & Landauer 1993](https://doi.org/10.1145/169059.169166) and [Virzi 1992](https://doi.org/10.1177/001872089203400407) (titles and DOIs verified via Crossref; content not re-read).
- **Completion-rate CIs.** The standard Wald interval "grossly understates" the width of the interval at small n. The recommended method is to "add two successes and two failures... then compute the confidence interval using the Wald method (the 'Adjusted Wald Method')" — [Sauro & Lewis 2005, *Proc. HFES* 49(24):2100–2103, DOI 10.1177/154193120504902407](https://doi.org/10.1177/154193120504902407).
- **Task times.** Task-time data are positively skewed. The geometric mean has "13% less error and 22% less bias than the sample median" — [Sauro & Lewis 2010, CHI, pp. 2347–2350, DOI 10.1145/1753326.1753679](https://doi.org/10.1145/1753326.1753679).
- **Think-aloud effects (Hertzum et al.).** Classic think-aloud has "little or no effect on behaviour apart from prolonging tasks." Relaxed think-aloud lengthened tasks, changed navigation and visual behaviour, and raised mental workload — [Hertzum, Hansen & Andersen 2009, *Behaviour & IT* 28(2):165–181, DOI 10.1080/01449290701773842](https://doi.org/10.1080/01449290701773842).
- **Think-aloud variants (Alhadreti & Mayhew).** Concurrent think-aloud detected more problems than retrospective think-aloud and was comparable to a hybrid. No reactivity was observed, and it needed much less evaluator time — [Alhadreti & Mayhew 2018, CHI, DOI 10.1145/3173574.3173618](https://doi.org/10.1145/3173574.3173618).
- **Counterbalancing precedent.** A VR-sickness study used Latin-square ordering of tasks — [Kim et al. 2018](https://pubmed.ncbi.nlm.nih.gov/29477332/). A general reference on within- versus between-subject designs is [Charness, Gneezy & Kuhn 2012, *J Econ Behav Org* 81(1):1–8, DOI 10.1016/j.jebo.2011.08.009](https://doi.org/10.1016/j.jebo.2011.08.009) (abstract not retrieved).
- **Caution on VR learning claims.** Higher presence in VR went with less learning and higher cognitive load — [Makransky et al. 2019](https://doi.org/10.1016/j.learninstruc.2017.12.007). A review of immersive VR in higher education is [Radianti et al. 2020, *Computers & Education* 147:103778](https://doi.org/10.1016/j.compedu.2019.103778) (title verified; content not re-read).
- **Koç constraints on recruiting students.** Researchers must not use students' routine class hours to recruit or run the study. Invitations must be non-coercive, and students may withdraw at any time without penalty. If extra credit is offered, an equivalent alternative must be available — [Koç IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).

### Inferences

**Counterbalancing**
- **Scheme.** Prepare Exercise Set 1 and Exercise Set 2. Each set has the same exercise types (hold/rotate, energy-profile scrubbing, curved arrows, R/S) with matched difficulty but different molecules or reactions.
- **Four sequences.** (Quest-S1 → Web-S2), (Quest-S2 → Web-S1), (Web-S1 → Quest-S2), (Web-S2 → Quest-S1). Three participants per sequence gives n = 12.
- **Recruitment buffer.** Recruit 14–15 people so that the design stays balanced after dropouts. Pilot participants are separate and excluded from the analysis.
- **If isomorphic sets are impossible.** Keep the fixed exercise set but state plainly that block-2 performance includes practice effects. Report every metric by position (first or second block).

**Carry-over**
- **Sources.** Expect content and procedural learning, residual cybersickness after a Quest-first block, and fatigue.
- **Mitigations.** Use a 5-minute break, the SSQ-1 re-baseline, a separate tutorial per platform, and a reminder that it is "not a test."
- **Analysis limit.** Asymmetric transfer cannot be estimated at n = 12, so report it as a limitation.

**Per-exercise metrics.** Define each before data collection.
- Completion: binary, with explicit success criteria per exercise type.
- Time on task: from app event logs, with defined start and end events.
- Hints: count and level.
- Errors: for example wrong arrow origin or target, or wrong R/S label.
- Moderator assists.
- Abandonment.
- SUS per platform, SSQ/VRSQ per time point, and interview themes.

**Reporting template**
- For each exercise type × platform: n attempted, n completed, completion % with adjusted-Wald 95% CI, geometric-mean time with range, and median and total hints.
- SUS mean, SD, 95% CI and individual dot plots per platform.
- Paired dot plots (one line per participant) instead of significance tests.
- If any test is run, label it exploratory and report the effect size with a CI.

**Small-sample bounds (my calculation).**

Completion rates (adjusted Wald, 95% CI):

| Completed / attempted | 95% CI |
|---|---|
| 12/12 | 72–100% |
| 11/12 | 62–100% |
| 10/12 | 54–97% |
| 14/14 | 75–100% |
| 15/15 | 76–100% |

Zero sickness stops: with 0 stops in n sessions, the exact two-sided 95% upper bound on the true stop rate is about 26% for n = 12 and about 22% for n = 15 (Clopper–Pearson).

**Think-aloud**
- If time on task is a reported metric, do not use concurrent think-aloud during the timed exercises.
- Use concurrent think-aloud only in the pilot sessions, or in a short untimed exploration task. Otherwise rely on a retrospective interview with cued recall.
- If the team chooses concurrent think-aloud for problem discovery (Alhadreti & Mayhew), say that task times are inflated and indicative only.

**Pre/post quiz**
- In a within-subjects design the post-quiz reflects both platforms plus a retest effect, so it cannot be attributed to either platform.
- Keep it to 5 items or fewer, report it descriptively as context, or drop it. This is consistent with the proposal's "no learning-gain claims."

**What not to claim**
- That MR is better or worse than desktop in general.
- Any learning gain or any platform effect on learning.
- "Statistically significant" differences, or "above-average usability" unless the CI excludes 68.
- That "no stopped sessions" means "safe."
- Generalisation beyond Koç CHEM 206/207 students, seated use, 20-minute exposures, and this app version.
- That higher engagement or presence implies learning.
- Novelty effects should be named as a likely contributor to positive MR ratings.

### Gaps
- No study was found that quantifies carry-over between HMD and desktop conditions for chemistry or 3-D manipulation tasks.
- The Charness et al. (2012) content was not retrieved.
- No source was found for think-aloud reactivity specifically inside HMDs.

---

## Q5. What safety and hygiene practices and exclusion criteria are standard for HMD studies?

### Takeaway
Meta's Quest 3 Health & Safety Warnings cover the following:
- A minimum age of 10, which varies by country.
- About 1 in 4,000 people may have seizures or blackouts triggered by light flashes or patterns, and anyone with a prior seizure or loss of awareness should consult a doctor.
- A doctor should be consulted before use in pregnancy, old age, binocular vision abnormalities, psychiatric disorders, heart conditions or other serious conditions, and by users of implanted medical devices.
- New users should start with sessions of at most 30 minutes followed by a 15-minute break.
- Passthrough lags and misrepresents depth.
- Glasses add a risk of facial injury.
- Infectious disease is listed as an impairment.

Meta says the facial interface must not be cleaned with alcohol or chemical cleansers and recommends silicone covers for shared headsets. No empirically validated hygiene standard exists. A published infection-control guideline recommends disposable or wipeable interfaces, detergent followed by disinfectant, hand hygiene, and excluding people with cold or flu symptoms or broken skin. Koç's FAQ requires parental consent for participants under 18, so recruiting only adults is simplest.

### Cited Findings
- **Minimum age and supervision.** Use is "subject to requirements that include a minimum age of 10 (requirements may vary by country)." "Children's use of Meta Quest should always be supervised by an adult..." — [Meta Quest 3 Health & Safety Warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Seizure risk.** "Some people (about 1 in 4,000) may experience severe dizziness, seizures..." The page says to consult a doctor before use after a previous seizure, loss of awareness or other epilepsy-linked symptoms. It says to stop immediately and consult a doctor after severe dizziness, seizures, eye or muscle twitching, or blackouts. It also states: "MR content may include flashes of light or patterns that may trigger seizures or other symptoms." — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Conditions requiring medical advice.** Meta says to consult a doctor before use if pregnant, elderly, or living with pre-existing binocular vision abnormalities, psychiatric disorders, a heart condition or another serious medical condition. For medical devices it says: "Maintain a safe distance between the medical device and your Meta Quest headset and controllers," consult the doctor or the device manufacturer, and stop if interference occurs. The headset contains magnets. Pre-existing acne, rosacea or melasma "may appear or worsen with use" — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Session length and breaks.** "For example, when you begin using your Meta Quest start with a maximum use period of 30 minutes plus a break of 15 minutes." "Start with short use sessions and long breaks when you are using a new headset or new content." "Different people may need different session and break durations." "Content selection and breaks and shorter session length can help you reduce VIMS." — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Symptoms that require stopping.** Meta lists the following, and says not to resume until fully recovered:
  - discomfort in the head, eyes, neck or chest;
  - seizures, loss of awareness or involuntary movements;
  - motion sickness, dizziness, disorientation, nausea or faintness;
  - unusual sweating or salivation;
  - eye strain, twitching, or blurred or double vision;
  - shortness of breath or palpitations;
  - tiredness;
  - skin pressure, chafing, itching or irritation.
  - Source: [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Impairment.** The "Impairment" section lists "Infectious disease" among conditions under which the headset should not be used. The page does not specifically address sharing with people who have contagious eye or skin conditions — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Passthrough.** "Passthrough may lag behind what is occurring in the physical world and may not accurately depict distance/depth or colors." "Passthrough sensors are not as clear or wide as your natural vision." — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/).
- **Glasses.** "Use with glasses may increase risk of facial injury if you fall or hit your face." — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/). If frames are too large for the included glasses spacer, third-party spacers or prescription lens inserts are an option — [Meta Help, "How to wear glasses while using Meta Quest"](https://www.meta.com/help/quest/3920738394639999/). The Quest 3's depth-adjustment buttons give more room for lens inserts, according to a search summary of [Meta Help, "Zenni VR prescription lenses for Meta Quest"](https://www.meta.com/help/quest/1050152622641152/); that page was not opened directly.
- **Facial-interface care.** Use a dry microfiber cloth for debris and hand-wash in cool water with a mild liquid detergent. Do not submerge the interface, and do not use chemical cleansers or alcohol. For sensitive skin, shared headsets or intense workouts, a silicone interface or cover can be wiped clean and does not absorb sweat — [Meta Help, "Meta Quest 3 facial interface care and maintenance"](https://www.meta.com/help/quest/835935301599524/).
- **Infection-control guideline for educational VR (Moore et al. 2021).**
  - Use a disinfectant approved by the regulator and the manufacturer, after a neutral detergent.
  - Replace Velcro straps and absorbent foam pads with cleanable or disposable ones, and discard disposable pads after each use.
  - Clean handheld devices with a new detergent wipe.
  - Perform hand hygiene before, during and after use.
  - People with cold or flu-like symptoms or broken skin should not use the device.
  - UV-C may supplement, but not replace, detergent cleaning.
  - Source: [Moore et al. 2021, *Front Digit Health* 3:628452, DOI 10.3389/fdgth.2021.628452 (PMC8521867)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8521867/).
- **Evidence gap.** Apart from one case series, "there are currently no studies that evaluate the efficacy of these solutions, nor is there any empirically supported guidelines or standard approaches to cleaning VR-headsets and controllers" — [Høeg & Lange 2022, survey of hygiene practices (AAU PDF; full text returned 403, quote from search snippet)](https://vbn.aau.dk/files/481804287/Hoeg_Lange_2022_Survey_of_hygiene_practices_Camera_Ready_.pdf).
- **Koç rules on students as participants.** Participants under 18 need signed consent from a parent or legal representative. Students may be volunteer participants only in research that is exempt (Level I) or minimal-risk — [Koç IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).
- **Fitness assumption.** The SSQ assumes participants are in their "usual state of fitness" before exposure — [Bimberg et al. 2020](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf).

### Inferences

**Proposed eligibility rules.** These are derived from Meta's warnings and Koç's FAQ; the final list is the team's choice.
- Include: age 18 or over, Koç students who have taken or are taking CHEM 206/207 (self-reported), and adequate vision with contact lenses or glasses that fit the spacer.
- Exclude:
  - any history of seizures, epilepsy, photosensitivity or unexplained loss of awareness (broader than "photosensitive epilepsy," matching Meta's wording);
  - pregnancy;
  - a heart condition;
  - an implanted electronic medical device;
  - a known binocular vision disorder;
  - a doctor's advice against VR;
  - an acute condition on the day: cold, flu or infectious disease, eye infection, broken or irritated facial skin, migraine, alcohol or drugs, or marked tiredness. Offer rescheduling in these cases.

**Collecting screening answers.** For sensitive items such as psychiatric disorders, present Meta's list and ask for a single "none of these apply to me" confirmation. Do not record which condition applied. This minimises special-category data (see Q6).

**Session safety**
- Seat participants on a stable, non-swivel chair with a clear desk area and secured cables. The experimenter stays within arm's reach.
- Set a stationary boundary.
- Check that the app contains no flashing or high-contrast strobing content.
- Cap continuous headset time at 20 minutes, below Meta's 30-minute example for new users.
- After the headset block, schedule a 5-minute break and an SSQ.
- Run a symptom check before the participant leaves, and ask symptomatic participants to rest until symptom-free.
- Log any adverse event and report it to the ethics committee if the approval conditions require it (**unverified** whether Koç's forms require this).

**Hygiene between participants**
- Hand hygiene for both the participant and the experimenter.
- A new disposable face cover per participant over a wipeable silicone interface.
- Wipe the silicone cover and the hard surfaces or controllers with a manufacturer-compatible, alcohol-free wipe; Meta forbids alcohol on the facial interface.
- Clean the lenses with a dry optical microfiber cloth only. This is general practice; Meta's lens instructions were not retrieved.
- Let surfaces dry, then store the headset bagged.
- Keep a cleaning log.

### Gaps
- Meta's lens and exterior cleaning article was not retrieved; the help URL returned 404.
- Meta's account-age rules for 10–12-year-olds and country-specific rules were not checked; they are irrelevant if participants are 18 or over.
- The full text of Høeg & Lange (2022) was not accessible.
- No Koç-specific HMD hygiene or occupational-safety policy was found.

---

## Q6. What does KVKK (Law No. 6698) require for participants' personal and special-category data, and what do Koç and other Turkish universities do in practice?

### Takeaway
The following data are personal data under KVKK:
- names and signatures on consent forms;
- contact details;
- audio or video recordings;
- any dataset coded with a key the team keeps.

Health-screening answers and symptom questionnaires (SSQ/VRSQ, MSSQ) are best treated as special-category "data concerning health." Processing them is prohibited unless an Art. 6(3) condition applies; for student research, the practical condition is explicit consent, together with Board-determined adequate measures. The information notice (Art. 10) must be given before processing. Since the KVKK Board's principle decision 2026/347, it must be laid out separately from the explicit-consent text, with a separate declaration for each.

Only data that cannot be re-linked even by matching ("anonymization") fall outside the definition of personal data. Pseudonymized (coded) data with an existing key remain personal data. Retention must be limited to the purpose. Destruction follows the controller's retention and destruction policy, with periodic destruction at intervals of at most six months.

Koç acts as data controller. It requires institutionally licensed storage (OneDrive or Google Workspace), classifies special-category data as "Confidential," and asks researchers who process personal data to contact its Research Data Coordinator and Data Privacy Coordinator.

### Cited Findings
- **The law.** Law 6698 was published in the Official Gazette on 7/4/2016, No. 29677 — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Definitions (Art. 3).**
  - "Explicit consent" means "freely given, specific and informed consent."
  - "Anonymization" means "rendering personal data impossible to link with an identified or identifiable natural person, even through matching them with other data."
  - "Personal data" means "any information relating to an identified or identifiable natural person."
  - Source: [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Principles (Art. 4).** Processing must be lawful and fair; data must be processed for specified, explicit and legitimate purposes; and data must be "relevant, limited and proportionate," and "stored for the period laid down by relevant legislation or the period required for the purpose" — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Conditions for processing (Art. 5).** "Personal data shall not be processed without explicit consent of the data subject," except under the listed conditions, which include legitimate interests that do not violate fundamental rights — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Special categories (Art. 6).** Special categories include "data concerning health" and biometric and genetic data. Paragraph (3), as amended on 2/3/2024 by Law 7499, prohibits processing them except under listed conditions. These include (a) explicit consent and (e) public health, preventive medicine, diagnosis and treatment "by persons subject to legal obligation of confidentiality or by competent public institutions." Paragraph (4) requires "adequate measures, as determined by the Board" — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Effective date of the 2024 amendments.** Secondary legal sources report that the Art. 6 amendments took effect on 1 June 2024 — [hukukihaber analysis](https://www.hukukihaber.net/kvk-kanununda-ozel-nitelikli-kisisel-verilerin-islenmesi-ve-yurt-disina-veri-aktarimi-kapsaminda-yapilan-degisikliklere-iliskin-degerlendirmeler); [Cottgroup](https://www.cottgroup.com/en/legislation/item/8-yargi-paketi-kapsaminda-6698-sayili-kisisel-verilerin-korunmasi-kanununda-yapilan-degisiklikler-ve-yansimalari).
- **Erasure (Art. 7).** Personal data must be erased, destroyed or anonymized when the reasons for processing no longer exist — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Transfers abroad (Art. 9, amended 2024).** Transfers need an adequacy decision or appropriate safeguards, such as Board standard contracts. Without either, transfers are allowed only if they are "incidental," for example with explicit consent "provided that he/she has been informed of the potential risks involved" — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Information duty and security (Arts. 10–12).** At collection, the controller must state its identity, the purpose, the recipients of any transfer, and the method and legal basis of collection, and must explain the data subject's rights. It must also take "all necessary technical and organizational measures" for security — [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Exceptions (Art. 28).**
  - (1)(b): the Law does not apply to data processed "for official statistics and provided that they are being anonymized for the purposes for such as research, planning and statistics."
  - (1)(c): the Law does not apply to processing "with artistic, historical, literary or scientific purposes... provided that... right to privacy or personal rights are not violated."
  - Source: [KVKK English text](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law).
- **Regulation on deletion, destruction and anonymization.** Official Gazette 28/10/2017, No. 30224, in force 1/1/2018, amended 28/4/2019, No. 30758.
  - Art. 10(2): anonymized data must be impossible to link to a person even when the controller or recipients use techniques "such as reversal and matching with other data."
  - Art. 11(2): the periodic destruction interval is set in the retention and destruction policy and "her halde altı ayı geçemez" (cannot in any case exceed six months).
  - Art. 11(3): controllers with no policy obligation must delete within three months.
  - Source: [KVKK regulation text](https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK).
- **Separation of notice and consent.** Communiqué on the Obligation to Inform (Official Gazette 10/3/2018, No. 30356) [Resmî Gazete](https://resmigazete.gov.tr/eskiler/2018/03/20180310-5.htm), Art. 5(1): when processing relies on explicit consent, informing and obtaining explicit consent "ayrı ayrı yerine getirilmesi gerekmektedir" (must be carried out separately). KVKK Board principle decision 2026/347 (18/2/2026; Official Gazette 24/3/2026) adds:
  - the information notice and the explicit-consent text must be drafted separately under different headings;
  - if both are on one page, they must appear one below the other with separate declarations for each;
  - the notice must be given before processing starts, whatever the legal basis;
  - "okudum ve anladım" ("I have read and understood") is the appropriate acknowledgement for the notice.
  - Source: [hukukihaber, reproducing the decision](https://www.hukukihaber.net/kvkknin-acik-riza-metni-ile-aydinlatma-metninin-ayri-ayri-duzenlenmesine-iliskin-ilke-karari).
- **Koç as data controller.** Koç University acts as "Data Controller" and treats special categories of personal data as "Confidential," with research data among its examples.
  - Storage: "Only secure cloud environments with which the University has a institutional license (OneDrive / Google Workspace) must be used." Restricted or Confidential data may not be stored on personal cloud accounts or WeTransfer.
  - Disposal: data must be deleted, destroyed or anonymized under the "Koç University Storage and Retention Policy," and sensitive printouts must be shredded.
  - Breaches: report suspected breaches to IT at once, given the 72-hour legal notification period.
  - Requests: KVKK requests go through Track-it.
  - Source: [Koç IT, "Protection of Personal Data"](https://it.ku.edu.tr/en/information-security/protection-of-personal-data/).
- **Koç research data management.** "For projects that do not require a DMP but collect and/or process personal data, the researcher should contact the Research Data Coordinator and the Data Privacy Coordinator." The RDM group draws on VPRI, the Library, Legal and IT, and a research data coordinator has run it since January 2023 — [Koç RDM, Data Management Plan page](https://research.ku.edu.tr/research-support-offices/research-data-management/data-managment-plan/); [Koç RDM overview](https://research.ku.edu.tr/research-support-offices/research-data-management/).
- **Generative AI and research data.** "Researchers should avoid analyzing data containing personal information using open-source GAI programs." GAI tools used in research need technical approval from the IT Directorate, and the contact is rdm@ku.edu.tr — [Koç IT, Generative AI: Researchers](https://it.ku.edu.tr/en/use-of-generative-ai/researchers/).
- **Koç retention policy.** Koç's personal-data retention and destruction policy (December 2023) exists, but its public URL now redirects (301) to a Koç SharePoint folder that could not be read publicly, so its content is **unverified** — [policy URL](https://my.ku.edu.tr/wp-content/uploads/2023/12/Kisisel_Veri_Saklama_ve_Imha_Politikasi_Aralik-2023.pdf).
- **Koç IRB3 templates.** The templates include an informed volunteer consent form (TR and EN) and a "Kişisel Sağlık Bilgilerini Araştırma Amacıyla Kullanma İzni" (permission to use personal health information for research) — [IRB3 Başvuru page](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/basvuru/). Accessing students' educational records, such as GPA, requires a separate signed consent — [Koç IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).

### Inferences

**Anonymization and pseudonymization**
- Law 6698's Art. 3 defines anonymization but no "pseudonymization" (my reading of the definitions list).
- Under Regulation Art. 10(2), a coded dataset whose key the team holds is not anonymous. Full KVKK duties therefore apply until the key and any other identifiers are destroyed.
- The application should say "pseudonymized during the study; anonymized after key destruction on [date]," not "anonymous data."

**Special-category data**
- The following should be treated as health data needing explicit consent plus adequate measures: the eligibility screen (even "none apply"), the SSQ/VRSQ and FMS symptom ratings, and the MSSQ if used.
- Use Koç's health-information permission template, or a clearly separate explicit-consent clause, laid out separately from the KVKK information notice as decision 2026/347 requires.

**Relying on the scientific-purposes exception**
- Art. 28(1)(c) excludes scientific processing only if privacy and personal rights are not violated. It is not a safe basis for skipping consent; Koç's ethics process expects informed consent in any case.
- Whether to rely on it at all is a question for Koç's Data Privacy Coordinator or Legal office.

**Minimisation plan**
- Do not collect student IDs or registrar data; CHEM 206/207 status is self-reported.
- Collect age bands rather than birth dates.
- Assign participant codes such as P01–P15. Keep the key list and consent forms separate from the data: on paper in a locked drawer, or in a restricted Koç OneDrive folder.
- Record audio only, never video or passthrough capture, and only with separate consent.
- Transcribe with redaction and delete the audio by a fixed date.
- Store app logs locally and then on Koç OneDrive or Google Workspace, without device or account identifiers.
- Use a project Meta account on the headset, not participants' accounts.
- Do not use non-Koç survey tools hosted abroad (for example personal Google Forms or Qualtrics), which would raise Art. 9 issues.
- Do not put transcripts into non-approved AI tools.

**Retention**
- State concrete dates in the consent form. For example, destroy the key, audio and consent copies after the final report is graded, and keep the anonymized dataset indefinitely.
- Confirm the required retention of signed consent forms with the CHR and the Data Privacy Coordinator, because Koç's policy is not public.

### Gaps
- Koç's retention and destruction policy and its Research Data Management Policy are both behind SharePoint login, so their content is unverified.
- The Board's "adequate measures" decision for special-category data (2018) and any post-2024 update were not checked.
- No public source documented typical retention periods for research data at Turkish universities; any "5 years" figure is **unverified**.
- The exact sub-paragraph letter of Communiqué Art. 5(1) could not be read because of encoding problems in the Resmî Gazete page; hukukihaber renders it as "(t)" and other sources as "(f)".

---

## Q7. How does Koç University's human-research ethics review work: committee, submission, documents, meeting frequency, turnaround, and student projects?

### Takeaway
Applications go to the **Koç University Committee on Human Research (CHR)**. The CHR Office pre-screens each application and routes it to a committee. Non-clinical behavioural and usability research such as OrgoXR falls under the **Social and Human Sciences Ethics Committee (IRB3)**, in Turkish "Koç Üniversitesi Sosyal Bilimler Araştırmaları Etik Kurulu," also styled KÜ-İAEK.
- **No online portal is described.** Applicants e-mail the application to **chr@ku.edu.tr** and also deliver a **wet-signed** hard copy to the secretariat.
- **Documents.** The latest application form, consent forms, all questionnaires, scales and interview questions, signed CVs, sponsor approvals (if any), and a research protocol.
- **Training.** Researchers must complete the relevant CITI course.
- **Meetings.** IRB3 meets roughly monthly. The remaining 2026 meetings are **6 Nov** (deadline **29 Oct**) and **4 Dec** (deadline **26 Nov**).
- **Turnaround.** Level II (expedited) reviews are usually decided in 1–4 weeks. Level III (full) reviews go to the monthly meeting and can take up to 8 weeks.
- **Student projects.** They need approval, and the faculty advisor is primarily responsible for obtaining it.

### Cited Findings
- **Scope and responsibility.** All human-subjects research must be reviewed and approved by the CHR, including "interviews, surveys, and questionnaires." The policy "also applies to students whose research is conducted under the advisement of a faculty member. However, the faculty member is primarily responsible for obtaining IRB approval" — [Koç CHR (English)](https://research.ku.edu.tr/research-support-offices/office-of-the-vice-president-for-research-and-innovation/committee-on-human-research/).
- **Review levels.**
  - **Exempt (Level I).** For minimal- or no-risk research with no deception, reviewed by one member. Exempt projects "must still complete a full application form and prepare an informed consent statement."
  - **Expedited (Level II).** Reviewed by fewer members without a convened meeting.
  - **Full (Level III).** For research with greater than minimal risk; "read, discussed and voted upon by the full IRB committee."
  - Source: [Koç CHR (English)](https://research.ku.edu.tr/research-support-offices/office-of-the-vice-president-for-research-and-innovation/committee-on-human-research/).
  - The Turkish FAQ adds that a full review must be read by at least two-thirds of members and approved by an absolute majority — [IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).
- **Committees.** IRB1 Clinical Research, IRB2 Biomedical Research, IRB3 Social and Human Sciences, and HADYEK Animal Research — [Koç CHR (English)](https://research.ku.edu.tr/research-support-offices/office-of-the-vice-president-for-research-and-innovation/committee-on-human-research/).
- **IRB3 scope.** IRB3 handles all human research outside interventional and non-interventional clinical research, for example observational or descriptive studies without bodily intervention (scale studies, surveys, "sistem-model geliştirme çalışmaları" [system and model development studies], web surveys) and "deney niteliği taşımayan" (non-experimental) research that uses no biological material — [IRB3 main page (TR)](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/).
- **Process.**
  - The CHR Office pre-reviews each project and routes it to the relevant committee.
  - All forms must arrive complete before the deadline.
  - Applicants must not start research or data collection before approval.
  - Full review can take up to 8 weeks, so applicants should allow time for revision requests.
  - Applications go by e-mail to chr@ku.edu.tr, with a printed copy to the secretariat.
  - The application form must be complete and wet-signed.
  - Source: [IRB3 Başvuru (application) page](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/basvuru/).
- **Required documents.** (1) The current application form, wet-signed. (2) Informed volunteer consent forms. (3) All surveys, scales and interview questions. (4) CVs signed by the research team. (5) Sponsor application and approval, if any (e.g., TÜBİTAK). (6) A research protocol summarizing the project — [IRB3 Başvuru](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/basvuru/).
- **Templates.**
  - [IRB3 Application Form EN v3.0](https://research.ku.edu.tr/wp-content/uploads/2026/02/IRB3-Basvuru-Formu-EN-v3.0-2.docx) and TR V3.0, both uploaded in February 2026.
  - [Informed Volunteer Consent Form (EN)](https://research.ku.edu.tr/wp-content/uploads/2025/12/Informed-Volunteer-Consent-Form-EN.docx) and a TR sample.
  - [Permission to use personal health information (TR)](https://research.ku.edu.tr/wp-content/uploads/2025/02/Kisisel-Saglik-Bilgilerini-Kullanma-Izni-Ornek-1.docx).
  - Researcher CV forms (TR and EN).
  - An amendment request form V2.0, also used for extensions.
  - Source: [IRB3 Başvuru](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/basvuru/). The files were listed but not downloaded or inspected.
- **IRB3 2026 meeting dates and deadlines.**

| Meeting | Deadline | Meeting | Deadline |
|---|---|---|---|
| 05.02 | 27.01 | 24.07 | 16.07 |
| 26.02 | 19.02 | 14.08 | 06.08 |
| 03.04 | 26.03 | 11.09 | 03.09 |
| 22.04 | 15.04 | 09.10 | 01.10 |
| 22.05 | 14.05 | **06.11** | **29.10** |
| 19.06 | 11.06 | **04.12** | **26.11** |

  Applications must reach the secretariat by the end of working hours on the deadline date. Files without wet signatures are not put on the agenda, and any date changes will be announced — [IRB3 Toplantı Takvimi (meeting calendar)](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/toplanti-takvimi/).
- **Turnaround.** Level II studies are "genellikle 1-4 hafta" (usually 1–4 weeks) outside busy periods. Level III studies go to the committee's monthly meeting, with decisions taking up to 8 weeks. Approval cannot be granted retroactively — [IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).
- **Student projects.** The FAQ asks "Öğrencilerin akademik araştırma projeleri de etik kurul izni gerektirmekte midir?" (Do students' academic research projects also need ethics approval?). Its answer is that all human research, including surveys and interviews, must be reviewed and approved before data collection — [IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).
- **CITI training.** Applicants must complete the course appropriate to their project. The IRB3 list includes "Social & Behavioral Research – Basic/Refresher" and "Students – Class projects," and the Responsible Conduct courses include "Responsible Conduct of Research for Engineers" — [IRB3 CITI page](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/citi-egitim-programi/).
- **Contacts.** IRB3 application and correspondence go to Tuğçe Kayalar, SNA Building Office 207, +90 212 338 08 38, chr@ku.edu.tr — [IRB3 contact page](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/faydali-linkler-iletisim/). The English CHR page lists two secretaries: Yüksel Kargı for IRB1 and IRB2 (+90 212 338 1176) and Tuğçe Kayalar for IRB3 and HADYEK (+90 212 338 0838) — [Koç CHR (English)](https://research.ku.edu.tr/research-support-offices/office-of-the-vice-president-for-research-and-innovation/committee-on-human-research/).
- **If routed to IRB2 (Biomedical).** The remaining 2026 meetings are 19.11 (deadline 12.11) and 17.12 (deadline 11.12). IRB2 has moved a deadline earlier for a holiday before: 22.05.2026, "Bayram tatili sebebiyle öne alınmıştır" (brought forward because of the Bayram holiday) — [IRB2 Toplantı Takvimi](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-biyomedikal-arastirmalar-etik-kurulu/toplanti-takvimi/).
- **The 29 Oct deadline falls on a national holiday.** 29 October is Republic Day. The holiday starts at 13:00 on 28 October, and "29 Ekim günü özel işyerlerinin kapanması zorunludur" (private workplaces must close on 29 October) — [Law No. 2429, Art. 1–2 (mevzuat.gov.tr)](https://www.mevzuat.gov.tr/mevzuatmetin/1.5.2429.pdf).

### Inferences
- **The effective 6 Nov deadline is probably 28 Oct before 13:00.** The listed 29.10.2026 deadline falls on Republic Day, unlike IRB2's adjusted date. The proposal's plan to submit in 9–15 Nov already misses it. Phone or e-mail the CHR on Monday 26 Oct to confirm.
- **Review level.**
  - An HMD study with health screening, a symptom questionnaire, and students as participants could be classed Level I/II (minimal risk, no deception) or Level III.
  - The FAQ's rule that students may take part only in exempt or minimal-risk research means the application must argue minimal risk explicitly, citing the safety measures, exclusions, the 20-minute cap and the stop rule.
  - Plan for Level III (the 4 Dec meeting) as the worst case.
  - Ask the CHR Office during pre-review whether the study stays in IRB3, given the "deney niteliği taşımayan" (non-experimental) wording, or goes to IRB2.
- **Who signs.** The faculty advisor should be the PI on the form, and both students and the advisor should hold CITI certificates. Ask the CHR whether "Students – Class projects" is enough or whether "Social & Behavioral Research – Basic" is expected.
- **Pilots need approval.** Pilot sessions with anyone outside the team are human-subjects data collection and need approval first. Technical dry-runs by the two developers, collecting no research data, are a reasonable exception to confirm with the CHR Office.

### Gaps
- IRB3 dates for 2027 are not published, so the meeting after 4 Dec is unknown and probably falls in January 2027 (**unverified**).
- The time from a meeting to the issued approval letter is not stated.
- The contents of the IRB3 EN v3.0 form were not inspected, for example whether it asks for a data management or KVKK section or for adverse-event reporting.
- The CHR Office's practice on holiday-shifted deadlines is unconfirmed.
- Whether usability studies by undergraduates are routinely granted exempt status is not documented publicly.

---

## Q8. What is the Koç University Fall 2026 academic calendar, and what public COMP 491 demo or poster information exists?

### Takeaway
The Fall 2026 term runs as follows:
- Classes: Mon 5 Oct 2026 to Fri 8 Jan 2027.
- Additional class days: 9–10 Jan.
- Finals: 11–22 Jan.
- Make-up exams: 23–24 Jan.
- Grades due: 27 Jan.
- Semester break: 25 Jan – 7 Feb.

The registrar summary lists no holidays, but statutory holidays still apply: Republic Day (from 28 Oct 13:00 to 29 Oct) and New Year's Day on Friday 1 Jan 2027. Thursday 31 Dec 2026 is not a statutory holiday. The proposal's poster event (8 Jan 2027) is the last day of classes, and its final report date (15 Jan 2027) falls inside finals. No official public 2026–27 COMP 491 poster or demo announcement was found.

### Cited Findings
- **Fall 2026 (registrar summary, English).** First day of classes 5 Oct (Mon); last day for notification of spring course listings 6 Nov (Fri); last day of classes 8 Jan (Fri); finals 11–22 Jan; final make-up exam days 23–24 Jan; grades due 27 Jan (Wed); final remedial exams 8–11 Feb — [Registrar, 2026–2027 Summary Version (EN)](https://registrar.ku.edu.tr/en/academic-calendar/2026-2027-summary-version/).
- **Additional entries (Turkish version).** Planning 15 Sept; enrolment 28 Sept – 2 Oct; additional class days 9–10 Jan (Sat–Sun); semester break 25 Jan – 7 Feb. Spring 2027 starts 8 Feb; Ramazan Bayramı / spring break is 8–12 Mar; spring classes end 28 May — [Registrar, 2026–2027 Özet Versiyon (TR)](https://registrar.ku.edu.tr/akademik-takvim/2026-2027-ozet-versiyon/).
- **Statutory holidays.** Under Law 2429, 29 October is the National Day, starting 28 October at 13:00. "1 Ocak günü yılbaşı tatili" (1 January is the New Year holiday) is a general holiday, and official offices close on these days — [Law No. 2429 (mevzuat.gov.tr PDF)](https://www.mevzuat.gov.tr/mevzuatmetin/1.5.2429.pdf).
- **COMP 491 official description.** "Computer Engineering Design Course / COMP 491: A capstone design course where students apply engineering and science knowledge in a computer engineering design project... Emphasis on communication, teamwork and presentation skills." The page lists projects up to the 2022–23 academic year and gives no demo or poster dates — [Koç Computer Engineering, Senior Design Project](https://eng.ku.edu.tr/en/computer-engineering/undergraduate/senior-design-project/).
- **COMP 491 timeline (secondary, paywalled).** A COMP 491 lecture deck hosted on CliffsNotes places a poster event on the last day of classes and the final report in finals week — [CliffsNotes listing](https://www.cliffsnotes.com/study-notes/16158339). This is **unverified**: the source is not official and the full content was not accessible.
- **Engineering Senior Design Day (search snippet).** A search snippet mentioned a College of Engineering "Senior Design Day" on 13 Jan 2023 at ENG Z50 and the Engineering Courtyard, but no page confirming it was retrieved (**unverified**).

### Inferences
- **Project weeks are not teaching weeks.** The proposal's "week 3 (9–15 Nov)," "weeks 7–8 (7–20 Dec)" and "weeks 8–10 (14 Dec – 3 Jan)" count from 26 Oct. Since classes began on 5 Oct, 9–15 Nov is teaching week 6 and 14 Dec – 3 Jan is teaching weeks 11–13 (my calculation). The protocol and ethics form should give calendar dates, not week numbers.
- **Recruitment pressure.** The study window overlaps end-of-term project deadlines and runs into the New Year holiday, so recruit early and schedule most sessions between 14 and 30 Dec. Finals (11–22 Jan) come after the poster, so participants are not in exam period during data collection.
- **Poster timing.** The poster event on 8 Jan (last day of classes) matches the secondary claim about the COMP 491 poster timing. The team should confirm the date and location with the course instructors.

### Gaps
- No official 2026–27 COMP 491 poster or demo date, location or format was found.
- Koç's own observance of the 28 Oct afternoon and any 31 Dec administrative-leave decision are unknown; such decisions are typically made late in the year.
- The detailed registrar calendar page renders dynamically and was not read; only the summaries were.

---

## Q9. Are the proposal's references [17]–[22] correct? (URLs resolve, titles exact, DOIs)

### Takeaway
- [18] is correct.
- [17] and [19] are essentially correct. [17] omits the book's editors. [19]'s URL could only be confirmed through 2026 archive captures, because ieee.org blocks automated clients.
- [20] and [21] carry outdated URLs that now redirect. Their titles are correct, but version or revision information should be added.
- [22] is a **major error**. Its URL now redirects to a different page that no longer carries a document with the cited title, and the policy has been superseded by Koç's "Use of Generative AI" policy.

### Cited Findings
| Ref | Status | Evidence | Corrected citation (IEEE style) | DOI |
|---|---|---|---|---|
| [17] Brooke 1996 | **Minor error.** Editors omitted; pages need a note. | Chapter title "SUS: A 'Quick and Dirty' Usability Scale"; book *Usability Evaluation In Industry*, 1996. Crossref lists editors P. W. Jordan, B. Thomas, I. L. McClelland and B. Weerdmeester, and gives pp. 207–212 for the CRC Press digital edition. The proposal's pp. 189–194 is the commonly cited print pagination; the print copy was not checked. — [Crossref chapter](https://doi.org/10.1201/9781498710411-35); [Crossref book](https://doi.org/10.1201/9781498710411) | J. Brooke, "SUS: A 'quick and dirty' usability scale," in *Usability Evaluation in Industry*, P. W. Jordan, B. Thomas, B. A. Weerdmeester, and I. L. McClelland, Eds. London, U.K.: Taylor & Francis, 1996, pp. 189–194. | 10.1201/9781498710411-35. This DOI is for the CRC edition; if it is cited, use that edition's pages (207–212) or omit the DOI. |
| [18] Kennedy et al. 1993 | **Correct** | Authors, title, journal, vol. 3, no. 3, pp. 203–220 and 1993 all match Crossref. The original capitalization is "Simulator Sickness Questionnaire: An Enhanced Method for Quantifying Simulator Sickness"; sentence case is acceptable in IEEE style. — [Crossref](https://doi.org/10.1207/s15327108ijap0303_3) | As written, plus doi: 10.1207/s15327108ijap0303_3 | 10.1207/s15327108ijap0303_3 |
| [19] IEEE Code of Ethics | **Correct, but the URL was verified only via archive** | The live URL returns HTTP 202 (bot challenge) to automated clients. The Wayback CDX index shows HTTP 200 captures of this exact URL on 8 Apr, 13 Apr and 19 May 2026. The page title could not be read in this session. — [Wayback CDX query](http://web.archive.org/cdx/search/cdx?url=ieee.org/about/corporate/governance/p7-8.html&filter=statuscode:200&limit=-3) | IEEE, "IEEE Code of Ethics," *IEEE Policies*, Sec. 7.8. [Online]. Available: https://www.ieee.org/about/corporate/governance/p7-8.html (accessed [date]). | none |
| [20] SE Code | **Minor error.** The URL is outdated (301 redirect) and the version is missing. | ethics.acm.org/... returns 301 to https://www.acm.org/code-of-ethics/software-engineering-code (HTTP 200 in a browser). The page reads "Software Engineering Code of Ethics and Professional Practice (Version 5.2) as recommended by the ACM/IEEE-CS Joint Task Force on Software Engineering Ethics and Professional Practices," with copyright 1999. The task-force name matches the proposal. — [ACM page](https://www.acm.org/code-of-ethics/software-engineering-code) | ACM/IEEE-CS Joint Task Force on Software Engineering Ethics and Professional Practices, "Software Engineering Code of Ethics and Professional Practice (Version 5.2)," 1999. [Online]. Available: https://www.acm.org/code-of-ethics/software-engineering-code | None for the web text. The ACM page says the code "was published as" Gotterbarn, Miller & Rogerson, *Commun. ACM* 40(11):110–118, 1997, [DOI 10.1145/265684.265699](https://doi.org/10.1145/265684.265699). |
| [21] NSPE Code | **Minor error.** The URL is outdated (301 redirect) and the revision date is missing. | The old URL returns 301 to https://www.nspe.org/career-growth/ethics/nspe-code-ethics-engineers, titled "NSPE Code of Ethics for Engineers \| National Society of Professional Engineers." The page labels the code "Code of Ethics for Engineers (rev July 2019)." The full text at https://www.nspe.org/career-growth/nspe-code-ethics-engineers and the [PDF](https://www.nspe.org/sites/default/files/resources/pdfs/Ethics/CodeofEthics/NSPECodeofEthicsforEngineers.pdf) both return HTTP 200. — [NSPE page](https://www.nspe.org/career-growth/ethics/nspe-code-ethics-engineers) | National Society of Professional Engineers, "NSPE Code of Ethics for Engineers," rev. Jul. 2019. [Online]. Available: https://www.nspe.org/career-growth/nspe-code-ethics-engineers | none |
| [22] Koç AI policy | **Major error.** The URL redirects to different content and the cited title is not found. | kolt.ku.edu.tr/artificial-intelligence/ returns 301 to the Office of Learning and Teaching "Faculty Support" page (#artificial-intelligence). That section presents "University-Wide Principles on Generative AI," cites the "Koç University Acceptable Use of Artificial Intelligence and AI Governance Policy," and points to the official "Use of Generative AI" policy "published by the Koç University AI Governance Committee." — [OLT Faculty Support](https://www.ku.edu.tr/en/explore/about-us/administrative-offices/office-of-learning-and-teaching/faculty-support/); [IT: Use of Generative AI](https://it.ku.edu.tr/en/use-of-generative-ai/). A KOLT post titled "Koç University Policy Statement Regarding the Use of Artificial Intelligence Tools (ChatGPT or other similar tools)" was indexed at kolt.ku.edu.tr/?p=3223, which now returns 301 to the OLT home page — [search listing](https://kolt.ku.edu.tr/?p=3223). Wayback shows the old KOLT page was live (HTTP 200) between Sep 2023 and Mar 2025 — [CDX](http://web.archive.org/cdx/search/cdx?url=kolt.ku.edu.tr/artificial-intelligence/&limit=-8&output=json). | Current policy (recommended): Koç University Information Technology Directorate, "Use of Generative AI." [Online]. Available: https://it.ku.edu.tr/en/use-of-generative-ai/ (and the "Students" subpage https://it.ku.edu.tr/en/use-of-generative-ai/students/). Original statement: Koç University Office of Learning and Teaching (KOLT), "Koç University policy statement regarding the use of artificial intelligence tools (ChatGPT or other similar tools)." Archived: http://web.archive.org/web/20250301114635/https://kolt.ku.edu.tr/artificial-intelligence/ (archived content not re-read). | none |

### Inferences
- **Access dates.** IEEE style expects "Accessed: [date]" for the online references [19]–[22]. Add access dates of 25 Oct 2026 or later.
- **Reference [22].** Because the proposal presumably cites [22] for its own disclosure of AI-tool use, the current IT-Directorate policy is the correct authority. Its rules include a written "AI Usage Statement" and, for researchers, no personal data in non-approved AI tools — [OLT Faculty Support](https://www.ku.edu.tr/en/explore/about-us/administrative-offices/office-of-learning-and-teaching/faculty-support/); [IT GAI Researchers](https://it.ku.edu.tr/en/use-of-generative-ai/researchers/).

### Gaps
- The current content and title of the IEEE page could not be read; a manual browser check is needed.
- The wording of the archived KOLT statement could not be read because Wayback rate-limited requests (HTTP 429). The exact original title should be confirmed in a browser.
- The print pagination of Brooke (1996) was not checked against a physical copy.

---

## Q10. Which sources should the protocol and ethics application cite? (Annotated sources)

### Takeaway
About 30 sources cover the protocol's needs. Usability: Sauro, Lewis & Sauro, Bangor. Sickness: Kennedy, Bimberg, Sevinc & Berkman, Kim, Brown, Young, Saredakis, Keshavarz & Hecht. Small-N reporting: Sauro & Lewis 2005/2010, Caine, Faulkner, Hertzum, Alhadreti & Mayhew. Safety and hygiene: Meta warnings, Meta facial-interface care, Moore et al. 2021. Turkish instruments: Uğur 2025 (SSQ), Çetin 2024 (VRSQ), Ugur 2022 (MSSQ-SF). KVKK: the law, the deletion regulation, Board decision 2026/347. Koç procedures: CHR and IRB3 pages, IT data rules, RDM pages, registrar calendar.

### Cited Findings
**Usability measurement**
- [Sauro 2011, MeasuringU "Measuring Usability with the SUS"](https://measuringu.com/sus/). Practitioner source for the scoring rules and the origin of the 68 average (500 studies). Cite it for the benchmark.
- [Sauro 2018, "5 Ways to Interpret a SUS Score"](https://measuringu.com/interpret-sus-score/). The curved grading table, adjective and acceptability mappings, and the percentile view. Good for interpretation text.
- [Lewis & Sauro 2022, "Sample Sizes for Comparing SUS to a Benchmark"](https://measuringu.com/sample-sizes-for-SUS-benchmark-tests). Typical SD of 17.7 and a sample-size table. Justifies the claim that n ≈ 12 detects only ~15-point differences.
- [Bangor, Kortum & Miller 2008, *IJHCI*](https://doi.org/10.1080/10447310802205776). Large-sample evaluation of SUS that proposes adjective and acceptability anchors.
- [Lewis 2018, "The System Usability Scale: Past, Present, and Future," *IJHCI*](https://doi.org/10.1080/10447318.2018.1455307). Authoritative review; cite it for SUS being the dominant standardized usability questionnaire.
- [Brooke 1996 (CRC record)](https://doi.org/10.1201/9781498710411-35). The original instrument.

**Simulator sickness and cybersickness**
- [Kennedy et al. 1993](https://doi.org/10.1207/s15327108ijap0303_3). The original SSQ and its weights.
- [Bimberg, Weissker & Kulik 2020 (PDF)](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf). Four pages on scoring pitfalls and reporting recommendations. Essential for the analysis plan.
- [Sevinc & Berkman 2020, *Applied Ergonomics*](https://doi.org/10.1016/j.apergo.2019.102958). Psychometric comparison favouring the VRSQ and CSQ over the SSQ in consumer VR.
- [Kim et al. 2018, VRSQ](https://pubmed.ncbi.nlm.nih.gov/29477332/). Origin of the VRSQ.
- [Stanney, Kennedy & Drexler 1997](https://doi.org/10.1177/107118139704100292). The cybersickness symptom profile differs from simulator sickness.
- [Young, Adelstein & Ellis 2007, *IEEE TVCG*](https://doi.org/10.1109/TVCG.2007.1029). Demand characteristics of pre-tests; cite it as a limitation.
- [Brown, Spronck & Powell 2022, *Frontiers in VR*](https://www.frontiersin.org/journals/virtual-reality/articles/10.3389/frvir.2022.945800/full). Baselines are non-zero, which argues for a pre-exposure SSQ.
- [Saredakis et al. 2020, meta-analysis](https://doi.org/10.3389/fnhum.2020.00096). Reference values for HMD SSQ scores.
- [Keshavarz & Hecht 2011, FMS](https://pubmed.ncbi.nlm.nih.gov/21901938/). Validated single-item in-exposure monitoring scale; basis for the stop rule.
- [Kourtesis et al. 2023, CSQ-VR](https://arxiv.org/abs/2301.12591). A newer alternative, with a Turkish validation pending.
- [Golding 1998](https://pubmed.ncbi.nlm.nih.gov/10052582/) and [Golding 2006](https://doi.org/10.1016/j.paid.2006.01.012). The MSSQ and its short form.

**Turkish instrument versions**
- [Uğur et al. 2025, Turkish SSQ (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11824521/). Usable, but note the modified scoring and partial fit.
- [Çetin, Zengin & Köse 2024, Turkish VRSQ](https://doi.org/10.5336/healthsci.2023-99370). A 20-minute VR exposure in 18–30-year-olds, close to the OrgoXR population.
- [Ugur et al. 2022, Turkish MSSQ-Short (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8996090/). Turkish norms.
- SUS-TR (Demirkol & Şeneler 2018). Psychometrics unverified (see Q1).

**Design, sample size and reporting**
- [Sauro & Lewis 2005, adjusted Wald](https://doi.org/10.1177/154193120504902407) and [Sauro & Lewis 2010, geometric mean of task times](https://doi.org/10.1145/1753326.1753679). Small-sample statistics for completion rates and times.
- [Caine 2016, CHI](https://doi.org/10.1145/2858036.2858498) and [Faulkner 2003](https://pubmed.ncbi.nlm.nih.gov/14587545/). Justification for n ≈ 12 and what it can and cannot find.
- [Hertzum et al. 2009](https://doi.org/10.1080/01449290701773842) and [Alhadreti & Mayhew 2018](https://doi.org/10.1145/3173574.3173618). Think-aloud trade-offs.
- [Makransky, Terkildsen & Mayer 2019](https://doi.org/10.1016/j.learninstruc.2017.12.007). Presence is not learning; supports "no learning claims."
- [Tran, Langlotz & Regenbrecht 2024, CHI](https://doi.org/10.1145/3613904.3642383). Presence measures are not validated for MR.
- [Harle & Towns 2011](https://doi.org/10.1021/ed900003n). Spatial ability in chemistry, for the rationale only.

**Safety and hygiene**
- [Meta Quest 3 Health & Safety Warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/). The primary manufacturer source for exclusions, age, breaks, passthrough and glasses.
- [Meta facial-interface care](https://www.meta.com/help/quest/835935301599524/). No alcohol on the interface; silicone covers for shared use.
- [Moore et al. 2021, infection-control guideline](https://pmc.ncbi.nlm.nih.gov/articles/PMC8521867/). A step-by-step protocol to adapt.

**Law and Koç procedures**
- [KVKK Law 6698 (EN)](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law), [deletion and anonymization regulation](https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK), and [Board decision 2026/347 (via hukukihaber)](https://www.hukukihaber.net/kvkknin-acik-riza-metni-ile-aydinlatma-metninin-ayri-ayri-duzenlenmesine-iliskin-ilke-karari). The legal basis for the consent texts.
- [Koç CHR](https://research.ku.edu.tr/research-support-offices/office-of-the-vice-president-for-research-and-innovation/committee-on-human-research/), [IRB3 application](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/basvuru/), [IRB3 calendar](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/toplanti-takvimi/), [IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/). The ethics process.
- [Koç IT personal-data rules](https://it.ku.edu.tr/en/information-security/protection-of-personal-data/) and [Koç RDM DMP page](https://research.ku.edu.tr/research-support-offices/research-data-management/data-managment-plan/). Storage and contacts for personal data.
- [Registrar 2026–27 summary (EN)](https://registrar.ku.edu.tr/en/academic-calendar/2026-2027-summary-version/) and [(TR)](https://registrar.ku.edu.tr/akademik-takvim/2026-2027-ozet-versiyon/), plus [Law 2429](https://www.mevzuat.gov.tr/mevzuatmetin/1.5.2429.pdf). Calendar and holidays.

### Inferences
- In the ethics application, cite primarily Meta's warnings, Moore et al. 2021, Keshavarz & Hecht 2011, Bimberg 2020 and the Koç and KVKK documents. Committees weigh concrete safety measures and legal compliance more than usability theory.

### Gaps
- Primary full texts were not accessed for SUS-TR, Kim 2018, Bangor 2009, Tullis & Stetson 2004, Brooke 2013, Hart 2006 or Høeg & Lange 2022.

---

## Q11. What concrete changes to the protocol and timeline follow?

### Takeaway
The plan to submit the ethics application in 9–15 Nov is the critical risk. It misses the 6 Nov IRB3 meeting, whose deadline is 29 Oct (a public holiday). It leaves only the 4 Dec meeting, with a 26 Nov deadline, before the planned 7 Dec pilot start. A full review can take up to 8 weeks, and any revision request would push approval into January 2027, after the 8 Jan poster.

The team should:
1. Contact the CHR on 26 Oct and try to submit by the effective 6 Nov deadline (probably 28 Oct before 13:00). Otherwise submit in early November so pre-review feedback can be addressed before 26 Nov.
2. Keep the session lean and bring the protocol in line with KVKK decision 2026/347 (see the list below).
3. Prepare a fallback poster plan that involves no human participants.

### Cited Findings
- **Deadlines and turnaround.** The IRB3 deadlines are 29.10.2026 (meeting 06.11) and 26.11.2026 (meeting 04.12), with wet signatures and e-mail submission required — [IRB3 calendar](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/toplanti-takvimi/). Level II reviews take 1–4 weeks, Level III up to 8 weeks, and there is no retroactive approval — [IRB3 FAQ](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/sikca-sorulan-sorular/).
- **Holiday.** The Republic Day holiday runs from 28 Oct 13:00 to 29 Oct — [Law 2429](https://www.mevzuat.gov.tr/mevzuatmetin/1.5.2429.pdf).
- **Calendar.** Classes end 8 Jan 2027 and finals run 11–22 Jan; 1 Jan is a statutory holiday — [Registrar EN](https://registrar.ku.edu.tr/en/academic-calendar/2026-2027-summary-version/); [Law 2429](https://www.mevzuat.gov.tr/mevzuatmetin/1.5.2429.pdf).
- **Amendments.** An amendment request form V2.0 exists for changes and extensions after approval — [IRB3 Başvuru](https://research.ku.edu.tr/tr/arastirma-destegi/vpri/etik-kurullar/koc-universitesi-sosyal-bilimler-arastirmalari-etik-kurulu/basvuru/).
- **Session length and SSQ timing.** Meta's example for new users is at most 30 minutes followed by a 15-minute break — [Meta Quest 3 warnings](https://www.meta.com/legal/quest/health-and-safety-warnings/quest-3/). The SSQ should be given before and after exposure in within-subjects designs — [Bimberg et al. 2020](https://cgvr.cs.uni-bremen.de/teaching/vr_literatur/On%20the%20Usage%20of%20the%20Simulator%20Sickness%20Questionnaire%20for%20Virtual%20Reality%20Research%20-%20Bimberg,%20Weissker,%20Kulik,%202020.pdf).
- **Separate consent texts.** Decision 2026/347 requires the notice and the explicit-consent texts to be separate — [hukukihaber](https://www.hukukihaber.net/kvkknin-acik-riza-metni-ile-aydinlatma-metninin-ayri-ayri-duzenlenmesine-iliskin-ilke-karari).

### Inferences
All items in this subsection are recommendations derived from the findings above.

**A. Timeline (concrete dates)**

| Date | Action |
|---|---|
| Mon 26 Oct | E-mail or phone the CHR Office (chr@ku.edu.tr; Tuğçe Kayalar, +90 212 338 08 38). Confirm (i) the effective deadline for the 6 Nov meeting given the 29 Oct holiday, (ii) the likely review level and committee (IRB3 or IRB2), (iii) the required CITI course, (iv) whether team-only technical dry-runs need approval, and (v) the required retention period for signed consent forms. |
| 26–28 Oct | If feasible, finalise and submit a complete, wet-signed package for the 6 Nov meeting. The advisor signs as PI. |
| By ~6 Nov (fallback) | If 28 Oct is impossible, submit in the first week of November rather than 9–15 Nov, so CHR pre-review corrections can be made before the 26 Nov deadline for the 4 Dec meeting. If the study is classed Level I/II, a decision may arrive within 1–4 weeks without waiting for a meeting. |
| 26 Nov | Last possible deadline for a 2026 IRB3 meeting (4 Dec). |
| Approval day + 1–3 days | Pilot with 1–2 non-team participants, analysed separately. Freeze the protocol. Make only changes covered by the approved text; anything else needs the amendment form and costs time. |
| 14–30 Dec | Main sessions: 12 completers (recruit 14–15). Plan about 90-minute slots and 2–3 sessions per day with one headset, so roughly 6 session-days. |
| 31 Dec – 3 Jan | Buffer and make-up sessions only. 1 Jan is a holiday. |
| 4–7 Jan | Descriptive analysis and poster figures. |
| 8 Jan | Poster, on the last day of classes. |
| 15 Jan | Final report, during finals week. |

- **Contingency if approval slips into January.** Present a no-participant evaluation at the poster. Options include system performance (frame time, latency), a heuristic evaluation or cognitive walkthrough by the two developers, and the approved protocol with a pre-registered analysis plan. Run the user study only after approval. State in the report that no participant data were collected before approval.

**B. Session protocol (target about 75–85 minutes; times are estimates)**

| Step | Content | Time |
|---|---|---|
| 1 | Information sheet, separate KVKK information notice ("read and understood"), separate explicit consent for health and symptom data, optional separate consent for audio recording | 8 min |
| 2 | Eligibility self-check ("none of these apply") and minimal demographics: age band, prior VR use, CHEM 206/207 self-report, vision correction | 3 min |
| 3 | SSQ-0 baseline (16 items) | 2 min |
| 4 | Optional pre-quiz (5 items or fewer, descriptive) | 3–4 min |
| 5 | Block 1, platform per sequence: tutorial plus Exercise Set 1 or 2. Quest: 20 min or less in the headset, with an FMS rating every 2–3 min and the stop rule | 20 min |
| 6 | SSQ-1, SUS, optional raw TLX | 5 min |
| 7 | Break (water, seated) | 5 min |
| 8 | Block 2, other platform and other set | 20 min |
| 9 | SSQ-2, SUS, optional raw TLX | 5 min |
| 10 | Optional post-quiz (same items) | 3–4 min |
| 11 | Semi-structured interview (audio only, if consented) | 8–10 min |
| 12 | Debrief and symptom check; participant leaves when symptom-free | 2–3 min |

**C. Instruments**
- **Core:** SSQ (scored as SSQ with Kennedy's bracketed formulas and as VRSQ), SUS, task metrics and the interview.
- **Optional:** raw NASA-TLX.
- **Drop:** presence and spatial tests from the main session.
- **Language:** choose one language for all participants. In English, use the original SUS, SSQ and VRSQ. In Turkish, use SUS-TR (with its caveat), the Turkish SSQ (Uğur 2025) scored with Kennedy's formulas, and the Turkish VRSQ (Çetin 2024).

**D. Design**
- Use a counterbalanced 2 (platform order) × 2 (exercise set) crossed design with 4 sequences × 3 participants.
- Use a separate tutorial per platform, and use identical success criteria and hint systems on both platforms.

**E. Success-criteria wording to put in the protocol**
- "SUS point estimate ≥ 68 for the Quest version, reported with SD and 95% CI (no claim of statistical superiority)."
- "No session terminated by the stop rule. Report SSQ and VRSQ at each time point, with the observed number of stops and its 95% upper bound."
- "Per exercise type × platform: completion (adjusted-Wald CI), geometric-mean time and range, and hints."
- "Pre/post quiz reported descriptively; no learning-gain or platform-effect claims."

**F. Ethics and KVKK package checklist**
- IRB3 EN v3.0 form, wet-signed.
- Research protocol.
- Recruitment text: no class time, no course credit, and no involvement of CHEM 206/207 instructors in selection.
- Information sheet.
- Separate KVKK information notice and explicit-consent texts, using Koç's health-information template or equivalent.
- All instruments (SSQ, SUS, TLX, quiz, interview guide, eligibility list).
- Signed CVs and CITI certificates.
- Safety and hygiene SOP.
- Adverse-event and stop-rule SOP.
- Data management note: Koç OneDrive/Workspace only, a code key stored separately, audio deleted by a fixed date, no AI tools on raw data, and contact with the Research Data and Data Privacy Coordinators.
- Statement that participation has no link to grades.

**G. Fix the references before submission:** see Q9. [22] in particular should be replaced by the current "Use of Generative AI" policy.

### Gaps
- The CHR's answers to the 26 Oct questions are unknown: effective deadline, review level, CITI requirement, and whether dry-runs need approval. These decide whether pilots can start in early December.
- The 2027 IRB3 meeting dates are not published.
- The official COMP 491 poster date and format were not confirmed.
- Koç's retention period for signed consent forms is unknown.
