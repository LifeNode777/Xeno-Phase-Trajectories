# XPT_LOG — Transition Geometry Testbed

> XPT_LOG records implementation history, experimental results, audits, rejected methods, and methodological decisions. It does not treat any intermediate PASS as validation of XPT.

## 2026-09-20: v0.1-v0.3 (ChatGPT)
- **Goal**: Does the amplitude metric separate the transition from noise?
- **Result**: No. distance(clean, null) ≈ distance(null, null). Metric is blind to phase.
- **Conclusion**: Pivot to trajectory geometry.

## 2026-09-20: v0.4 (ChatGPT)
- **Goal**: Is R_sigma universal?
- **Result**: No. "NLSE-surrogate" is a synthetic curve, not actual NLSE.
- **Status**: DIAGNOSTIC CODE EXPERIMENT, not a result.

## 2026-09-20: v0.6 (ChatGPT) + audit (Qwen)
- **Goal**: Trajectory geometry (Procrustes distance).
- **Bug**: procrustes_distance() silently drops 3D→2D (z-drop). Table is internally inconsistent.
- **Status**: FAILED / METHODOLOGICAL PROTOTYPE.
- **Next step**: v0.7 with the fix + H0 baseline.

## 2026-09-20: v0.7 result + audit patch v0.7.1 (Qwen leg)
- v0.7 (ChatGPT leg) ran the registered design; decision rule FAILED on all 4 systems.
- Audit findings (Qwen leg): F1 nulls re-detected own windows -> D_NN measures window arbitrariness, not H0 spread; F2 rule denominator wrong - disjointness q95(CC)<q05(CN) already holds for NLSE (0.008<0.374) and Duffing (0.224<0.779); F3 VdP D_CC=0.78 traces to relax-band bistability (durations 5.78/11.58, ratio 2.0); F4 NLSE null rejection 934/1024 = selection bias.
- Patch v0.7.1 = 3 hunks: CUSUM changepoint relax; nulls evaluated in clean window; rule v2 (disjointness) primary. Predictions P1-P5 pre-registered BEFORE any run.
- Runner: ChatGPT leg (Qwen leg sandbox unavailable this session).
- Status: predictions pending. If P1-P5 fail, Qwen audit is falsified -> correction logged here.

## 2026-09-20: v0.7.2 (GPT leg) — audit (Qwen leg)
- Compliant: window inheritance, seed-pair D_CC, D_NN descriptor-only, gates v2, degenerate->NO_VERDICT, health gate, bimodality WARNING, tau-MI-once, real tests.
- **BLOCKER**: window = [onset, onset+16] fixed (relax never detected; causal anchor dropped); slice-then-embed makes embedding impossible for tau>=5 (16-3*tau<2); v0.7 taus (7-59) imply 100% rejection -> UNHEALTHY -> NO_VERDICT everywhere.
- Pre-registered P6: as-is run returns NO_VERDICT/UNHEALTHY for NLSE, Duffing, VdP.
- Proposed v0.7.3 = 3 hunks: embed-then-slice OR anchor+CUSUM window with end-onset >= (m-1)*tau+32; payload SHA-256 in provenance; split rejection rates.
- **Status: PROPOSED / NOT EXECUTED.**
- One run to settle P6. No further versions this leg.

## 2026-09-20: decision — TS definition retained from v0.7; v0.7A = v0.7 + H1-H4
- v0.7.2 PASS = VOID AS SCIENTIFIC RESULT (detector off-target: windows ~8.5-20 s vs control 4.0 s).
- v0.7.2 elements retained: window inheritance, gate v2, D_NN descriptor, health gates.
- v0.7.2 elements rejected: scalar detector, anchor removal, paired-only nulls.
- v0.7 frozen as historical result.
- v0.7A preregistered: P1-P4 + falsification clause.
- Detector-without-anchor question deferred to separate detector-validation package.

## 2026-09-20: blind detector audit (control t=4.0 s, anchor withheld)
- v0.7.2 scalar: 100% detection, 0% within 2 s -> REJECTED (detects late attractor events).
- v0.7 trajectory: NLSE on-target blind (0.23 s); VdP/Duffing systematic late bias (2.2-2.8 s) => v0.7 verdicts for these systems are oracle-conditional; Rossler 0/32 honest.
- Decision: v0.7 RETAIN_AS_BASELINE, NOT_UNIVERSAL.
- Next preregistered question: blind onset fix (H-a local-MAD threshold / H-b CUSUM; H-c complexity detector for Rossler). Acceptance: median |err| <= 1 s, within_1s >= 0.9.
- Open: provenance fields (executor, code/ensemble sha256) for this audit JSON.

## 2026-10-16: Gate 0 baseline audit — Grok audit and manifest added
- **Action:** Added the Grok Gate 0 audit report and its machine-readable manifest under `sim/baseline_audit/`.
- **README status:** Changed the Synthetic Benchmark v0.8 status from `REPRODUCED` to `PARTIALLY_REPRODUCED`.
- **Decision:** Gate 0 remains CLOSED with a `PARTIALLY_REPRODUCED` verdict. The status reflects the evidence and limitations documented in the baseline audit; it does not claim complete independent reproduction.
- **Scope:** This update records the audit and evidence-status correction. It does not modify the historical findings or establish Gate 1 validity.
- **Next step:** Develop and evaluate a dedicated Gate 1 blind-onset experiment. Gate 1 requires its own implementation, predefined acceptance criteria, execution provenance, and results. Existing v0.8 results are historical baseline evidence, not Gate 1 validation.
- **Evidence:** `sim/baseline_audit/BASELINE_AUDIT_1_Grok_Gate_0.md`; `sim/baseline_audit/Manifest_Grok_Gate_0.json`.

## 2026-11-08: Gate 1 Blind Onset Validity Protocol — "Quarantine Chamber" Infrastructure Established
- **Action:** Constructed the complete, isolated infrastructure for GATE 1: Blind Onset Validity, fulfilling Phase 1 of the `ACTION_PLAN_Gate1.md` specification. The framework enforces "blindness by process, not by hash" to rigorously characterize change-point detectors without look-ahead bias.
- **Artifacts Added:**
  - `generator.py`: Synthetic trajectory engine (NLSE_A/P, Duffing, VDP, Rössler) that strictly separates physical truth (`t_true`) from observable detectability (`t_det`) via an oracle mechanism.
  - `run_blind.py`: Subprocess isolation wrapper executing detectors in a sterile temp directory with minimal env vars, featuring `leakage_canary()` to actively probe and block any seed/truth data leakage.
  - `evaluator.py`: Statistical judge utilizing Wilson score intervals for False Alarm (FA) rates, enforcing strict capability verdicts (`STABLE`, `PARTIAL`, `INVISIBLE`, `FALSE_POSITIVE_CANDIDATE`), and validating against the `oracle_ceiling`.
  - `baseline_detector.py`: Reference implementations (`center` prior-guess, `cusum_lv` variance-based, `spectral` frequency-based) to prove the benchmark's ability to discriminate and penalize naive approaches.
  - `run_calibration.py`: Orchestrator for exploratory hyperparameter tuning (FA <= 2% budget) and blind execution.
- **Exploratory Calibration Results:** 
  - Confirmed `center` is vetoed (100% FA).
  - Proved `cusum_lv` is structurally `INVISIBLE` to NLSE_P (phase-only transitions).
  - Validated the `leakage_canary_clean: true` guarantee across all baseline runs.
- **Decision/Status:** Gate 1 infrastructure is now `ESTABLISHED`. The current commit intentionally omits the actual XPT detector implementation to maintain protocol integrity. All calibration runs are explicitly labeled as "EXPLORATORY".
- **Scope:** This update provides the foundational quarantine chamber and baseline characterization tools. It does not yet constitute a validation of the XPT detector itself.
- **Next step:** Implement the XPT detector within this isolated framework, execute the pre-registered blind onset evaluation, and log the formal Gate 1 verdict based on the predefined acceptance criteria (median |err| <= 1s, within_1s >= 0.9).
- **Evidence:** `sim/GATE_1/ACTION_PLAN_Gate1.md`, `sim/GATE_1/generator.py`, `sim/GATE_1/run_blind.py`, `sim/GATE_1/evaluator.py`, `sim/GATE_1/baseline_detector.py`, `sim/GATE_1/run_calibration.py`, `sim/GATE_1/calibration_report.json`, `sim/GATE_1/calib.log`.

## 2026-11-14: Gate 1 Confirmatory Baseline Characterization (Dual-Executor Reproduction)
- **Action:** Executed `run_confirmatory.py` (seed 20261110, N=200) on two
  independent executors: Grok and Qwen.
  Same code (sha256: 283662ad), same calibration cfgs (sha256: 3273ec57),
  same seed. Both runs completed with canary clean pre+post.
- **Result:** 20/20 verdict agreement across all 10 cells (5 systems × 2 noise
  levels × 2 methods). Key findings:
  - cusum_lv: INVISIBLE on NLSE_P (both nu), FPC on Duffing/VdP/Rössler,
    STABLE/PARTIAL on NLSE_A. Confirms structural blindness to phase-only
    transitions and lack of selectivity against non-solitonic dynamics.
  - spectral: STABLE on NLSE_A/NLSE_P/Duffing/VdP (FA=0), INVISIBLE on
    Rössler. Strong baseline with known limitation on deterministic chaos.
- **Status:** BASELINE CHARACTERIZATION COMPLETE. XPT detector NOT_EVALUATED.
  This is not a Gate 1 verdict — it characterizes the instrument chamber and
  provides the reference pattern that detector.py must beat or complement.
- **Evidence:** (only Grok files, i dont have Qwen files because this cocksucker cannot generate files for this shit after running code in his lame sandbox blocked by limits)
  - `sim/GATE_1/run_confirmatory.py`
  - `sim/GATE_1/confirmatory_report.json`
- **Next step:** hard drugs, fuck work 🙃

## 2026-11-14: Gate 1 evaluator amendment v1.1 — fixed timing reference
- **Change:** Updated `sim/GATE_1/evaluator.py` so that capability verdicts always use onset-localization accuracy relative to the physical intervention time, `t_true`. Removed the automatic switch to `t_det` and the associated `CEILING_MIN` constant.
- **Reason:** `t_det` is an operational reference defined by a sustained deviation threshold between the intervened trajectory and its unmodified twin. It is not a proven earliest-detection bound. A detector can accurately localize the intervention without matching this auxiliary reference.
- **Observed case:** In the existing baseline report, spectral detection on `NLSE_A` at noise level `0.20` achieved 197/197 hits within ±1 T_c of `t_true`, a median absolute error of 0.09375 T_c, and 0/200 false alarms. The previous evaluator nevertheless returned `PARTIAL` because it switched the hit-rate reference to `t_det`.
- **Compatibility:** Both timing-reference metrics remain in the report. The legacy field `oracle_ceiling_primary` is retained as a diagnostic statistic, with an explicit comment that it is not a proven performance ceiling. The returned `adjusted` flag is retained and is always `False`.
- **Scope:** Numerical acceptance thresholds, false-alarm checks, abstention limits, and the existing `t_det >= 0` trial-eligibility rule are unchanged. Reported timing performance therefore remains conditional on that eligibility rule.
- **Verification:** Applying the revised decision rule to the 20 stored baseline method/condition results changes one verdict label: spectral `NLSE_A|0.2`, from `PARTIAL` to `STABLE`. Targeted checks confirm that false-alarm, eligibility, and abstention vetoes remain active. This is a re-evaluation of stored metrics, not a new benchmark execution.
- **Evidence preservation:** The original confirmatory report remains unchanged. Any re-evaluation must be saved separately and identified as using evaluator v1.1. Future confirmatory runs must identify the amended evaluator and freeze its rules before execution.
- **Status:** Evaluation-rule correction only. The XPT detector remains `NOT_EVALUATED`; this amendment does not establish a Gate 1 verdict for XPT.

## 2026-11-20: Gate 1 baseline repair — first in my life GitHub Actions run 🫅🏻
- **Execution.** Manually launched `XPT-BASELINE-REPAIR-1.1` on `main` at commit `36fae55`. Run #1 completed on its first attempt in 3 min 15 s and produced a 117 KB results artifact.
- **Protocol.** Thresholds and timing corrections were calibrated on seed `20261108` (N=120), then frozen for the exploratory recheck (`20261109`, N=150) and diagnostic verification (`20261116`, N=200). Evaluator v1.1 scored onset estimates within ±1 T_c of the physical intervention time `t_true` on eligible transition trials (`t_det >= 0`).
- **Results.** All 20 method × system × noise verdicts agreed across the two stages. At both noise levels, `spectral` was `STABLE` on NLSE_A, NLSE_P, Duffing and VdP, and `INVISIBLE` on Rössler. `cusum_lv` was `PARTIAL` on NLSE_A and Rössler and `INVISIBLE` on NLSE_P, Duffing and VdP.
- **Change from the November 14 run.** Under the repaired calibration, CUSUM on Rössler moved from `FALSE_POSITIVE_CANDIDATE` to `PARTIAL`. Its verification hit rate was 72.0% at ν=0.05 and 57.5% at ν=0.20, while `spectral` recorded zero hits at both levels. On Duffing and VdP, CUSUM cleared the false-alarm veto but still failed to localize onset reliably. The November 14 report remains the record for its original configuration.
- **Status.** `BASELINE DIAGNOSTIC COMPLETED`. Rössler now has a measured classical reference for the future XPT comparison. The XPT detector remains `NOT_EVALUATED`.
- **Evidence.** [GitHub Actions run #1 and results artifact](https://github.com/LifeNode777/Xeno-Phase-Trajectories/actions/runs/44791570343) · [Runner at the executed commit](https://github.com/LifeNode777/Xeno-Phase-Trajectories/blob/36fae55/sim/GATE_1/run_baseline_repair.py).

## 2026-11-22: Split XPT Detector Tracks (GPT/Qwen vs. Grok) & Multi-Model Rate-Limit Attrition
- **Context**: Ongoing XPT detector construction following the November 20 `XPT-BASELINE-REPAIR-1.1` GitHub Actions baseline run (`36fae55`), now split across two parallel development tracks (`GPT & Qwen` on one leg; `Grok` on the second leg) while keeping `evaluator.py v1.1` / frozen verification rules as the common judge.
- **Operational Failure Mode (AI Attrition & Limits)**: During live debugging and cross-checks, multiple AI systems hit usage/rate caps or session limits mid-flight (ChatGPT Codex/Work cap, Grok free-tier cap, and Qwen4-Max daily cap), reinforcing the rule: AI narrative summaries are not execution proof; only raw attached artifacts, scripts, hashes, and reproducible runs count.
- **Status**: DETECTOR UNDER CONSTRUCTION — XPT detector remains `NOT_EVALUATED` for Gate 1. Neither parallel track is claimed as validated until raw artifacts are collected and evaluated without narrative shortcuts.

## 2026-11-23: Gate 1 baseline repair — run #1 archived in the repository
- **Archive.** Preserved the original 60-file ZIP from the 2026-11-20 `XPT-BASELINE-REPAIR-1.1` GitHub Actions run alongside its [summary](sim/GATE_1/runs/2026-11-20-baseline-repair/SUMMARY.md), [frozen baseline configurations](sim/GATE_1/runs/2026-11-20-baseline-repair/frozen_configs.json), and [capability matrix](sim/GATE_1/runs/2026-11-20-baseline-repair/capability_matrix.json). The full execution record is now available beyond the workflow’s 30-day artifact retention period.
- **Integrity.** All 56 entries in the ZIP’s internal SHA-256 manifest were verified. SHA-256 of the [original ZIP](sim/GATE_1/runs/2026-11-20-baseline-repair/xpt-baseline-repair-1.1-44791570343-1.zip): `4679855e0ae90f913e046a3d5ae368749169be437e01ef56d5e39ee91bccefb9`.
- **Use in the historical pilot.** Future XPT candidates can be compared with the frozen `cusum_lv` and `spectral` baselines trial by trial. The archive retains transition and control predictions, evaluator timing references, and observation hashes for checking regenerated inputs.
- **Provenance and status.** [Actions run #1](https://github.com/LifeNode777/Xeno-Phase-Trajectories/actions/runs/44791570343) executed at `36fae55`. Commits `12fdfab` and `7002151` archived its outputs. Gate 1 classical baseline diagnostic: `COMPLETED`. XPT detector: `NOT_EVALUATED`.

## 2026-11-27: Gate 1 — dedicated folders established for both detector development tracks
- **Action.** The detector split recorded on November 22 now has two sibling folders under `sim/GATE_1/`. Each track has its own README documenting its detection rule and its relationship to the shared blind-onset protocol.
- **Grok track.** On November 25, commit `da3ef82` added the [Geometric Onset Detector README](sim/GATE_1/GROK_line/README.md). The proposed detector measures the mean distance to nearby states in a delay embedding of the observed trajectory. A magnitude CUSUM accumulates changes in that distance to identify a sustained shift in local geometry.
- **GPT/Qwen track.** On November 27, commit `9362a2c` added the [Local Prediction-Error Onset Detector README](sim/GATE_1/GPT_QWEN_line/README.md). This line uses nearby reference states to forecast how the trajectory will move next. The current v0.4 candidate estimates onset when the observed motion repeatedly departs from a supported six-step forecast.
- **Common evaluation.** Both tracks address the same question: can the detector localise the physical intervention from the observable trajectory alone while controlling false alarms on unchanged trials? Both use the [Gate 1 evaluator v1.1](sim/GATE_1/evaluator.py) and the same archived [`spectral` and `cusum_lv` baselines](sim/GATE_1/runs/2026-11-20-baseline-repair/SUMMARY.md), with results compared per system and noise level.
- **Status.** Both development tracks are now documented on `main`. Formal Gate 1 status for both tracks: `NOT_EVALUATED`.

## 2026-11-29: Track A opens alongside Gate 1 — geometry after onset detection
- **Action.** Opened `sim/TRACK_A/` and published [VoidProbe After Onset Detection: Why We’re Opening Track A](sim/TRACK_A/Why_We%E2%80%99re_Opening_Track_A.md).
- **Exploratory result.** Across eight Duffing trajectories, onset was fixed at sample 400. All four geometry components met the stability criteria with the longer windows. With the shorter windows, only *onset* and *deformation* met them.
- **Next step.** Vary the window boundaries on fresh Duffing trajectories, then compare each perturbed oscillator with its undisturbed twin using matched windows. Can ordinary motion produce the same four-component signature?
- **Status.** Track A is open. Both Gate 1 detector candidates remain `NOT_EVALUATED`.

## 2026-12-05: Gate 1 — paired comparison of four onset detectors
- **Execution.** Compared `spectral`, `cusum_lv`, GPT/Qwen v0.4 and Grok v0.4 on identical held-out Duffing and Rössler recordings at two noise levels. Candidate thresholds were set on separate calibration data before evaluation.
- **Result.** Spectral hit 155/160 Duffing interventions at each noise level, with no control alarms. On Rössler, variance CUSUM hit 114/160 and 100/160. GPT/Qwen abstained on 577/640 intervention recordings; Grok alarmed on 395/640 controls. Neither prototype displaced the stronger classical reference.
- **Status.** Exploratory comparison completed. Formal Gate 1 validation remains open.
- **Evidence.** [Run report, figure and reproducibility archive](sim/GATE_1/runs/2026-12-05-paired-detector-comparison/README.md).

## 2026-12-05: Track A — can ordinary Duffing motion mimic deformation?
- **Execution.** Compared 32 triplets, each with a reference, a forcing-switch run and an untouched comparison run. Analysis started at sample 400 in both fixed windows.
- **Result.** The switched run was farther from the reference in 30/32 short windows and 31/32 long windows, with 30 triplets holding that ranking in both. The score ranges overlapped in both windows; in triplet 10, the untouched run ranked higher in both.
- **Decision.** Keep deformation as a candidate feature, not as evidence of intervention on its own. Next: test whether geometry adds information beyond simpler signal features measured on the same intervals.
- **Evidence.** [Track A report and run artifacts](sim/TRACK_A/Duffing_32_Triplets.md).
