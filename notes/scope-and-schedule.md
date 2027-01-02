# Scope and schedule, 2026-12-15

**Scope is closed (Marty, 2026-12-15: "thats it. no more scope creep").** Run LQN and the other good models through three kinds of data, and report what happens, good or bad.

| Stage | Data | Truth |
|---|---|---|
| 1. Simulated | 59 development systems; then 31 held out + 90 at new parameters | Exact |
| 2. Cleanish experiment | Chaotic Jerk Circuit | From part values, after calibration |
| 3. Wild | ENSO; human ECG; one laser or chemical record (proposed) | None; published estimates at best |

**Methods (proposed final list):** simple linear local fit; LQN; So et al.; global cubic fit; Kobayashi reservoir; reservoir denoising followed by LQN.
**Proposed cuts:** neural ODEs and other extra learned models; Lorenz-96; any further wild data; a full Shilnikov analysis (report near-returns only).
New ideas go in a "next paper" list.

**Wild-data rule:** settings frozen beforehand. "No fixed point found" and "rates not reliable" are valid results.

## Schedule (first draft Fri 2027-01-29, confirmed by Marty 2026-12-15)

| By | Done |
|---|---|
| Until Mon Jan 4 | Everything is work in progress: code, notebooks, pages |
| Tue Dec 29 - Sun Jan 3 | **Review before the freeze**: methods, notebooks, check.sh, evaluation plan, board pages |
| Mon Jan 4 | Methods tuned on development systems, frozen and committed (moved from Jan 8, Marty 2026-12-17) |
| Fri Jan 8 | Boards assembled and powered up |
| Fri Jan 15 | Final simulated tests run once. Circuit calibrated and recorded (after the freeze) |
| Fri Jan 22 | Circuit and wild data analysed; all figures |
| Sat Jan 23 - Thu Jan 28 | **Review of the draft**: results against the evaluation plan, figures, claims, references |
| Fri Jan 29 | Complete first draft. Then sell the paper |

Circuit late: write everything else and slot it in; hold the draft date unless boards arrive after Jan 15.

## Scope locked (Marty, 2026-12-15 evening)

Simulations -> jerk board + Lorenz board -> a few wild data sets. Periodic, steady and trending records are OUT of scope: the scanner only labels them "not our case" and stops (needed because it currently gives false A grades on them: results/easy-cases.txt). Changes from here only to fix issues that show up.

**Done 2026-12-18 (`scan.record_check`, thresholds from `bench/not_our_case.py` on development records + made-up negatives):** steady = noise estimate >= 0.5 of the spread; trending = a straight line in time explains >= 0.65 of a coordinate's variance (narrow margin: Arneodo over 100 turns scores 0.53, made-up trends 0.74+); periodic = broadband share of the spectrum (power outside narrow lines at the harmonics) < 0.003 (limit cycles <= 0.00014, development chaos >= 0.023). Result: 354/354 development records (59 systems, full and embedded, 0/1/3% noise) "ours"; 18/18 negatives caught. Quasi-periodic records are not tested. `results/easy-cases.txt` (rerun): periodic (clean, 1%), steady and trend now labelled and not scanned; a stable focus KICKED BY RANDOM FORCING passes as "ours" (broadband 0.88) and gets one B candidate. OPEN for Marty: is a noise-driven steady record in or out? It has a real (stable) fixed point.

## Wild-type data: four checks (agreed with Marty, 2026-12-15)

Label: "wild type" (Marty's). Three data sets: ENSO, human ECG, Santa Fe laser. The 1993 copper data is unlikely to be recovered (Marty, 2026-12-16); use it only if it turns up. Only for wild-type data; simulations and circuits have answer keys.

1. **Surrogates.** Phase-randomized (IAAFT) copies of each record, same settings. Compare how often a candidate is graded good with the real record.
2. **Split record.** Both halves separately; agree within stated error bars.
3. **Predict, then look.** Estimate from the first part, predict growth rate and frequency of later close passes, score on the held-back part against a simple baseline.
4. **Outside knowledge.** Write down the published value and its source before running.

Exact thresholds must be written here before the Jan 4 freeze, tested on development systems only.

### Easy-to-hard ladder (Marty, 2026-12-16)

Marty: include a low-dimensional wild-type set so there is some success to show, and also see where the method fails. Same three data sets, no additions. To avoid cherry-picking: write the selection reason and a predicted outcome for each BEFORE running LQN on it, then report all three.
- Laser: predicted success. Check the published attractor dimension and record length first (from memory: Lorenz-like, dimension about 2; unverified).
- ECG: uncertain. ENSO: predicted failure or "cannot say".
- Success is hoped for, not assumed. If the laser fails, that is reported, and the two circuits are the real-world successes.

### Goal order: where first, how unstable second (Marty, 2026-12-16)

Marty: finding the fixed point should be the goal we can reach; measuring stability is hard. So quantify why it is hard, say which time series we expect to work, and report a confidence on the eigenvalues during the fit. Sharpens the existing uncertainty/calibration contribution; not new scope.

1. Report in tiers: location; unstable or not; then each eigenvalue with its own interval, or "not supported".
2. Why it is hard, as measurable ratios: (a) contraction time vs smoothing window and sample spacing; (b) spread of the data off the sheet vs noise; (c) number of independent visits; (d) curvature across the neighbourhood.
3. Confidence per eigenvalue: resample whole VISITS (not samples) for scatter; vary window and k to expose bias, which resampling alone cannot see (smoothing bias gives a tight interval around a wrong value).
4. Calibrate on development systems: a 90% interval should contain the truth about 90% of the time. Freeze by Jan 4.
A theoretical limit on any method stays in `notes/later/next-paper.md`.

### Estimator fixes found while building the notebook (2026-12-16), development systems only, before Jan 4

- `bench/estimators/local.py` with deriv='sg' smooths the velocity but returns RAW positions. On Rossler at 1% noise, k=480, window 13, smoothing both moved the fast eigenvalue from -3.0 to -6.4 (true -5.69); window 9 cubic gave -4.7. Test smoothing both across development systems.
- Fixed k in a longer record shrinks the patch and can make noise errors worse. The k rule should look at patch size against noise, not a count alone.
- The sign of the smoothing bias depends on the smoother: -4.6 (benchmark) vs -7.4 (both smoothed), same window, no noise. Extrapolating the trend as the window shrinks may be a correction.
- Every window tried can be biased the same way, so "vary the window" gives a range that still misses the truth. Look at the trend, not only the spread.

### Notebook + cross-check for every method (Marty, 2026-12-16)

Each method (LQN, So, Kobayashi, and any later mix or new idea) gets a notebook that ties to the paper text, and is written as a separate code line from the evaluation code in `bench/`. Checks, in order:
1. By hand: an example with an answer we can work out or that was published.
2. Notebook vs evaluation code: same data in, same answer out. LQN done: `bench/crosscheck_notebook.py`.
3. Known truth: a few simulated development systems, clean and noisy.
4. Bench data: the jerk board, once it arrives and after the freeze.
Order: finish LQN (Marty reviewing), then So, then Kobayashi. No wild-type data in any notebook until its predictions are written down.
Equal tuning effort: same development systems, same number of settings tried, all logged.
Limit: both LQN code lines were written by the same author, so agreement catches coding slips, not shared wrong ideas. Checks 1 and 3 cover those.

Part of the pipeline (Marty, 2026-12-16): `./check.sh` must pass before any evaluation run, including the Jan 4 freeze and the Jan 15 final run. New methods join by adding `bench/crosscheck_<method>.py` and a notebook; the script picks them up.

### Collect media as we go (Marty, 2026-12-16)

Phone video or photos only; no editing or production before the paper. Files go in /data/marty/circuit-media/{jerk,lorenz}, not in git.
Shot list for each board: (1) unboxing; (2) bare board, both sides, sharp and well lit (the solder-side photo is needed before power anyway); (3) soldering; (4) FIRST POWER, start filming before switching on; (5) first chaotic trace on a screen; (6) anything that goes wrong.

### Terse paper, deep backup (Marty, 2026-12-16)

The paper stays terse, in the journal's style. The repository carries everything needed to reproduce it. The reader to write for: the graduate student who has to reproduce this, and that student's AI assistant.
- Every number and figure in the paper gets one line in `paper/REPRODUCE.md`: the command, the settings, the data, the expected value, the run time.
- Every method and every processing step (patch detector, scoring) gets a notebook that shows what worked, what didn't, and what we changed.
- Mistakes we found stay on the record, with what they did to the results.
- A short `AGENTS.md` tells an AI assistant where things are, what to run first (`./check.sh`), and the rules (held-out systems).

### TISEAN joins as an evaluated model (Marty, 2026-12-16)

TISEAN's `upo` (Hegger, Kantz & Schreiber) is a full competitor: same development systems, same logged tuning effort, same scorer, own notebook section and cross-check. It gives a point's location and its unstable eigenvalue only, so score it on those and mark the rest "not given", not wrong.
**Evaluated models are now:** straight-line local fit; LQN; So; TISEAN upo; global cubic fit; Kobayashi reservoir; combinations of these (reservoir denoising then LQN; So to locate, LQN to measure, if its probe holds up). Models close at the Jan 4 freeze. Data sets and questions stay locked.

**TISEAN patches go upstream (Marty, 2026-12-16):** the maintained home is https://github.com/DynamicsAndNeuralSystems/tisean (University of Sydney, GPL v2). We do not publish our own copy. If we patch it, we clone that repository and send a pull request. Candidates, after the paper draft: a `upo` test on the Henon map; a note on building with f2c/fort77. Marty approves before anything is posted.

**TISEAN pull request waits (Marty, 2026-12-16):** use our patched build for a while; send the pull request when it is stable. Local branch `upo-test` in `/data/marty/tisean/sydney` (not committed or pushed yet): a `upo` test on the Henon map. Build with FORTRAN 77, no source changes: `FC=f77 LDFLAGS=/usr/lib/x86_64-linux-gnu/libf2c.a ./configure && make` gives 70 of the 80 programs, `upo` included. Not checked with gfortran; their automatic tests would do that.

**Timing (Marty, 2026-12-16):** the TISEAN pull request goes out around publication, when this repository goes public. Security fixes are a separate, later pull request; tell the maintainers privately first.

**TISEAN posted (Marty, 2026-12-17):** PR DynamicsAndNeuralSystems/tisean#2 (myfgets newline fix + test) and issue #3 (who we are, F77-only builds, offers, how to report security). This replaces "PR at publication". Fork martykube/tisean; review copy was martykube/tisean#1 (closed).

**Framing (Marty, 2026-12-17): the modern approach is part of the claim.** Descriptions and the paper's contributions should cover the breadth, not only the result: a wide net of methods; a new method (LQN) compared fairly with published ones; a pipeline from article to explanatory notebook to tested production code, cross-checked on every commit; benchmarks released as a product; perhaps a better modeling approach; a paper that is easy to reproduce. Short descriptions: claude.ai doc "Stability from data: short descriptions".

**TISEAN source (Marty, 2026-12-17):** this repository builds TISEAN from the fork https://github.com/martykube/tisean (Sydney's version plus our open pull requests), pinned by commit in `bench/tisean/build-upo.sh`. This replaces "we do not publish our own copy" above. `upo` output is byte-identical to the Sydney build.

**TISEAN source (Marty, 2026-12-19):** build `upo` from the maintained repository https://github.com/DynamicsAndNeuralSystems/tisean, pinned at 9677d01 (`bench/tisean/build-upo.sh`). This replaces the fork pin above; the only Fortran difference was `--version` help text, and `upo` gives the same results. For reproducing an older paper, fall back to the archive repository (martykube/tisean-archive).

## Plan to the freeze (Marty, 2026-12-21 evening)

Claude's work lands by Mon Dec 28 (review week Dec 29 - Jan 3). Order:
1. Freeze the k rule (long-record k, hybrid), rerun confidence calibration.
2. Single-signal (delay) embedding for LQN: moved up, because ECG, ENSO and the laser are single signals and TISEAN upo sees one.
3. So estimator: least-squares S, delay structure, kappa / matrix-count check (trim to least-squares S if short on time).
4. Wild-type check thresholds, tested on development systems.
5. Laser / ECG / ENSO predictions written before running.

**Decided:** a steady record kicked by random forcing (stable fixed point) is OUT: label it "not our case"; listed in `notes/later/next-paper.md`.
6. Bench plan (new, Marty 2026-12-21): boards and order, per-board calibration with truth error bars, records per board (count, length, sample rate, settings), replicates, file naming and checksums, rig (powered USB hub into beelink; Pi 5 only if the bench moves), parts check against the Dec 14 DigiKey order.
7. Tuning log per method (equal effort shown, not claimed); a script for every figure before its data exists.
8. **Kevrekidis-group model added (Marty, 2026-12-21; reverses the Dec 15 cut of neural ODEs for this one model):** the integrator-embedded network of Rico-Martinez, Kevrekidis and co-workers (Farber, Lapedes, Rico-Martinez, Kevrekidis 1993, arXiv:comp-gas/9305001; Rico-Martinez et al. 1992, Chem. Eng. Comm., with Kube and Hudson). A small network is trained inside a Runge-Kutta step so the model is a vector field; fixed points by Newton on the learned field, eigenvalues from its Jacobian. Lives in stability-from-data like So and Kobayashi (estimator, notebook, cross-check, reproduction report on their van der Pol test with --force). Same equal-effort tuning on development systems. Heavy runs may go to AWS (kiter-claude).

**Decided (Marty, 2026-12-21):** no separate review package for Ramiro: the first draft (Jan 29) goes to him. Three wild data sets, no additions (swap in a published chemical-reaction record only if the laser looks shaky). A board farm (several boards as replicates) is a stretch goal inside phase 2. Board blog posts wait until after the draft.

**Phases (Marty's framing, 2026-12-21):** 0 get ready (research, models, tuning on development systems, freeze Jan 4); 1 simulated test, once, on held-out + new-parameter systems; 2 jerk and Lorenz boards against known answers; 3 wild data from easy to hard (laser, ECG, ENSO). One-pager: claude.ai doc "Stability from data: execution plan to first draft".

**Known weakness found 2026-12-21 (rknet notebook, section 6):** the frozen k rule over-widens on strongly curved systems under noise. Arneodo, 1% noise, 300 turns: LQN worst error ~80% at the k the rule picks, 3-7% at k 240 (results/k_rule.csv). The rule still wins on the pooled development systems; report the per-system losers. Not reopened before the freeze unless the network sweep shows it is typical.
**Kevrekidis network, first results:** bench/estimators/rknet.py + notebooks/rknet.ipynb (cross-check passes, bit-identical). Arneodo full state: all 3 points, 1-5% worst error clean and at 1% noise. Their 1993 van der Pol test: location right every time, stability sign right in 3 of 6 seeds, rotation 5-6x too fast (data only on the cycle, so the origin is extrapolation). Tuning sweep: bench/rknet_tune.py (12 settings, logged), queued after the embedding sweep.

## Wild data: the philosophy (Marty, 2026-12-26)

- **Validation happens on known answers.** Simulated systems and the two circuits are where models are torture-tested and scored, existing ones and the latest pretrained ones alike.
- **Wild data is the real test, and it is exploratory.** The ladder is: works (Santa Fe laser A), maybe works (ECG), no way it works (ENSO). The point is not a score but to show where the field wants to go, characterising real systems from their data, and what is missing to get there.
- **The wild-data section of the paper reports what happens and names the gaps.** It makes no accuracy claims beyond the pre-registered checks.

**Settings proposed by Claude for the freeze (Marty deferred, 2026-12-26; revisit in review week):**
1. ECG: lead 1, hour 2 of record 16265 (skip the first hour), 460,800 samples, chosen by rule before opening.
2. ENSO: the anomaly column, monthly as given.
3. Wild checks: a candidate fixed point counts only if it beats 19 of 20 IAAFT surrogates and the two halves of the record agree within their error bars. Laser outside knowledge: published Lorenz–Haken fits, values written down with sources before running.
4. DynaMix (and Panda if in) run on all three with the same rules.

**Initial guess assumed (Marty, 2026-12-26).** The paper takes the fixed point's initial guess as given and explains why it is easy in low dimension (slow flow near the point, many near passes, a small space to scan; development scan results support it). Where that breaks (high dimension, heavy noise, few visits) goes in the gaps, with the wild data.

**Pretrained models: corpus labels before the freeze (2026-12-26).** Our 90 systems come from dysts, which is likely in both DynaMix's and Panda's training data. Before Jan 4: get each model's training-system list (Panda: `training_info.json` on Hugging Face; DynaMix: paper or Julia training repo), pin it in `bench/truth/pretrained_corpus.csv`, and label every benchmark system **in-corpus**, **in-corpus equations at unseen parameters** (the fresh-parameter set) or **out-of-corpus** (circuits, wild data, anything absent from the lists). The pretrained family is reported in those three columns, never blended. Raised by a side-agent review; matches the in/out-of-corpus split decided 2026-12-25.

**DynaMix adapter, first look (2026-12-26, Claude; one development system, not a result yet).** DynaMix's map F (30-dim latent) has no exact fixed point near Lorenz's, only a slow point (|F(z) - z| = 0.075 of a typical step), so `bench/estimators/dynamix.py` uses slow-point analysis (Sussillo & Barak 2013). At the slow point near C-: location (-7.6, -9.4, 27.9) vs true (-8.5, -8.5, 27.0); a complex pair rotating at 10.57 rad/s vs true 10.20 (4 %), but damped (Re -7.9) where the truth is unstable (Re +0.094); the leading modes are real and stable. DynaMix knows where the point is and how fast the flow turns around it, not that it is unstable. Rossler: no slow point found yet. Open decisions for Marty (see the module docstring): slow-point threshold, which 3 of 30 eigenvalues count, gate noise. Corpus facts: `notes/pretrained-corpus.md` (Lorenz is in DynaMix's test set, not training).

**DynaMix development grid (2026-12-26, Claude; AWS c7i.8xlarge, 13 min).** `bench/dynamix_tune.py`, 55 3-D development systems, 86 fixed points, noise 0/1/3 %, stride 1/4 x context 512/2000, both eigenvalue rules, slow-point thresholds 0.05-0.5; table `results/dynamix_tune.txt`. Best settings locate 14-17 % of fixed points; **none has every eigenvalue within 10 % and none gets the stability type right** (median worst error 111-115 %). Marty's open decisions barely matter: the two eigenvalue rules give identical scores, the threshold moves "located" from 5 % to 11 %. Control before believing it: DynaMix forecast quality on the same records (running next). Five runs whose free run blew up were rerun with the fix and count as misses where nothing was found.

**DynaMix control: forecasting (2026-12-26, AWS, `bench/dynamix_forecast_check.py`).** Same 55 development systems and records, context 2000, stride 4, published forecaster. Short term: median error over one turn 0.27 std vs 0.99 for persistence (beats persistence on 87-89 % of systems), over five turns 0.95-0.97 vs 1.08 (chaos). Long term: attractor overlap (Hellinger, 3-D histograms) median 0.38-0.40, under 0.3 on 20-24 %. Never blew up. **So DynaMix forecasts these systems reasonably and partly reproduces their attractors, yet gets no fixed point's stability right: it learns to move like the system without learning its fixed-point structure.** Candidate headline for the pretrained part of the paper; one model, one extraction method (slow points), development systems only.

**Correction (2026-12-26, prompted by a side-agent review): the slow-point readout was part of the zero.** Independent check, `bench/dynamix_trajectory_check.py`: DynaMix generates 300 turns, and our full-state LQN pipeline reads fixed points off that trajectory; reference = the same LQN on the true record at the same sampling and length. 55 development systems:

| noise | LQN on | found | type right | all within 10 % | median worst |
|---|---|---|---|---|---|
| 0 % | true record | 88 % | 83 % | 51 % | 3.6 % |
| 0 % | DynaMix trajectory | 37 % | 34 % | 5 % | 21.8 % |
| 1 % | true record | 80 % | 73 % | 45 % | 7.5 % |
| 1 % | DynaMix trajectory | 37 % | 36 % | 5 % | 20.8 % |

So DynaMix's own dynamics carry partial stability information (the right type for about a third of fixed points) that the slow-point readout loses entirely. Its eigenvalues are still poor: off by a median 21 % against 4-8 % from the true record, and within 10 % for only 5 %. **Revised candidate headline:** a pretrained forecaster reproduces the motion well and the fixed-point structure only partly; how much you recover depends on how you read it. **Decision for Marty:** which readout the paper scores for DynaMix (the trajectory readout is the fairer, method-independent one; proposed: report both).

**Decided (Marty, 2026-12-26):** the paper reports **both** DynaMix readouts, the slow-point readout and the trajectory readout (classical LQN on DynaMix's generated trajectory, matched against LQN on the true record).

**Item 2, single-signal embedding: results and proposed rule (2026-12-26, Claude; Marty confirms in review week).** Sweep `bench/embed_rule.py`, 59 development systems, first coordinate only, 24 settings x 3 noise levels, 86 min on x1prime; table in `results/embed_rule.txt`. Single-signal recovery is weak: at best about half the fixed points are found and 19 % (0 % noise), 6 % (1 %) and about 0 % (3 %) have every eigenvalue within 10 %, far below full state. Lag 0.25 tau0 is best or tied at every noise level. **Proposed: m = 3, lag = 0.25 tau0**: m = 4 is slightly better on clean data (19 % vs 13 %, overlapping intervals) but m = 3 holds up better under noise and finds more points (39 % vs 28 %, averaged over noise). For the paper: the gap between single-signal and full-state recovery is a result, and the reason the boards record three channels.

**Decided (Marty, 2026-12-26):** single-signal embedding rule frozen: m = 3, lag 0.25 tau0.

**SINDy and Panda added (Marty, 2026-12-28).** Same 55 development systems and records as the DynaMix checks (`notebooks/models_review.ipynb`). SINDy (polynomial, STLSQ, `bench/estimators/sindy.py`): all eigenvalues within 10 % for 59 / 60 / 44 % at noise 0 / 1 / 3 % (LQN on the same records 51 / 45 %). Panda (panda-72M) read through LQN on its 300-turn forecast: 0 %; its one-turn forecast is the best of all (0.09 std) but its long forecast stops moving on 91 % of systems.

**Decided (Marty, 2026-12-28):** SINDy frozen at polynomial degree 3, STLSQ threshold 0.01 (alpha 0.05, derivative window 5, 40 Newton starts, >= 3 votes, merge radius 0.2).

**Framing (Marty, 2026-12-28):**
- LQN is classical local analysis (local quadratic fit, Newton step, Jacobian), rediscovered rather than invented. That is its strength: anyone can work through the math, its failure modes are understood, and it needs only good data near the fixed point. The paper sells the benchmark and the findings; LQN is the transparent baseline, and the learned models are asked to supply it better data (trajectories, short forecasts, restarts near the fixed point).
- Possible overlap between the development/evaluation systems and the pretrained models' training corpora is acknowledged up front. We cannot measure it, because neither model's training list is fully reported (DynaMix's names appear only in a figure; Panda's 20 held-out founders are not named). Labels we cannot verify are "unknown", not guessed (notes/pretrained-corpus.md).

**Item 4, wild-data checks tested on development systems (2026-12-26, Claude; AWS, 18 min).** `bench/wild_checks.py`: the frozen single-signal pipeline (m 3, lag 0.25 tau0, first coordinate) on 55 3-D development systems; a candidate counts only if it beats 19 of 20 IAAFT surrogates AND both halves of the record give a matching candidate (within 0.3 std, same stability type). Table `results/wild_checks.txt`.

| noise | true points found | surrogate check keeps | split-half keeps | BOTH keeps | false kept / record (both) |
|---|---|---|---|---|---|
| 0 % | 46 of 86 | 59 % | 41 % | 26 % | 0.02 (of 0.35) |
| 1 % | 36 | 50 % | 61 % | 25 % | 0.00 (of 0.38) |
| 3 % | 32 | 50 % | 25 % | 9 % | 0.02 (of 0.29) |

*Rerun 2026-12-31 (beelink, with the shared `bench/lqn.py`): BOTH keeps 23 / 25 / 9 %, 0.00 false per record at every noise; found 48 / 36 / 33. The code gives identical rows with and without the LQN change on the same machine; the small shift from the AWS run is most likely floating-point differences between machines flipping borderline candidates (same code and pinned libraries; not confirmed). `results/wild_checks.txt` now holds the rerun.*

The two-check rule almost never passes a false fixed point, but it also throws away three quarters of the real ones (nine tenths at 3 % noise): a "not found" on wild data is weak evidence of absence. The surrogate check alone keeps about half the true points with 0.05-0.13 false per record. **Decision for Marty (review week):** keep both checks (conservative, proposed: a wild-data claim should be hard to make) or surrogate check only; either way the wild-predictions note should say what a pass and a miss mean, using these rates.

**Decided (Marty, 2026-12-26):** wild-data candidates must pass both checks (beat 19 of 20 IAAFT surrogates and split-half agreement within 0.3 std, same stability type). Surrogate-only rejected.
