# Grok Developmental Line — Protocol (Gate 1)

**Status of this line:** UNDER CONSTRUCTION  
**Common judge:** `evaluator.py` v1.1 (frozen)  
**Reference baseline:** spectral + cusum_lv (characterised, not to be modified)

---

## 1. Hard rules (non-negotiable)

1. **Blindness by process**  
   Detector receives only `observations.npy` + frozen `cfg.json`.  
   Zero imports of generator, evaluator, ground truth, seeds, or any path that could leak timing.

2. **Artefacts only**  
   AI narrative is not evidence. Only:
   - source files with sha256
   - raw pred.json
   - evaluator output
   - unit-test stdout
   count as proof.

3. **Separate folder**  
   Everything lives under `sim/GATE_1/GROK_line/`.  
   Never overwrite historical detectors or baseline code.

4. **Seed discipline**  
   - Diagnostic / calibration seed: `20261108` (or the seed frozen in the baseline repair run)
   - Confirmatory seed: must be different and declared before the run
   - Never tune on the confirmatory seed.

5. **FA budget first**  
   No claim of “better than classical” is allowed until control FA is brought under the protocol budget (target ≤ 2 % on full diagnostic controls, then freeze).

---

## 2. Current state of the Grok line (2026-11-25)

| Version | Feature | CUSUM semantics | Status |
|---------|---------|-----------------|--------|
| v0.1 | volume | broken (NaN reset) | REJECTED – FA catastrophe |
| v0.2 | shape ratio | broken | weak on phase-only |
| v0.3 | mean NN-distance | broken (NaN reset) | exploratory only |
| **v0.4** | mean NN-distance | **magnitude-CUSUM (fixed)** | **current candidate** |

Critical fix in v0.4:
- Feature series is now compact (only stride positions).
- CUSUM runs on a NaN-free series and indices are mapped back.
- Honest name: magnitude-CUSUM (accumulation on |z| − k).

Smoke after fix (seed 20261116, N=12/cell, no tuning):  
almost everything fired → expected, because default h/k were calibrated under the broken accumulator.

---

## 3. Mandatory sequence (do not skip)

**A. Unit tests** (already written)  
Must pass before any further work.

**B. Smoke on diagnostic seed** (small N, label EXPLORATORY)  
Confirm that the accumulator now behaves and that FA is high (proves the fix).

**C. Calibration (Krok C)**  
- Seed: diagnostic (20261108 or equivalent frozen diagnostic seed)
- Full controls (target N ≥ 200 per cell if possible)
- Tune only `h` and `k` (and optionally `lag_comp` per system×noise if pre-registered)
- Stop criterion: control FA ≤ 2 % (Wilson upper bound preferred)
- Freeze the resulting cfg. Record sha256 of cfg + detector.

**D. Exploratory full run on diagnostic seed** (N=200)  
Evaluator v1.1, report raw numbers + Wilson intervals. Label EXPLORATORY.

**E. Freeze**  
Commit:
- detector_v04.py (or renamed detector_GROK_v04.py)
- frozen cfg
- unit-test results
- calibration report
- sha256 manifest

**F. Confirmatory run**  
New seed, never seen before. No further parameter changes.  
Evaluator v1.1 → formal capability verdicts.

**G. Pairwise comparison vs classical**  
Per-trial, not aggregate: both / only-XPT / only-classical / both-miss.  
Especially interesting on NLSE_P and Rössler.

---

## 4. What success looks like for this line

Not “beats classical on every cell”.

Success is:

1. Control FA under budget.
2. On NLSE_P (phase-only) – clear, non-trivial hit rate that classical CUSUM cannot achieve.
3. On Rössler – either honest INVISIBLE or a measurable complementary signal.
4. Timing errors that are not systematically late (no attractor-chasing).
5. All claims reconstructible from the public artefacts alone.

---

## 5. Forbidden moves

- Tuning on the confirmatory seed.
- Changing generator or evaluator.
- Calling the result “Gate 1 passed” before the confirmatory + independent review.
- Fusing with loss-of-coverage or any other signal before the pure NN-distance line has a frozen, low-FA cfg.
- Selective reporting of cells.

---

## 6. Next concrete action

Run the unit tests → confirm they pass → execute Krok C (calibration of h/k on diagnostic controls) → freeze cfg → proceed to exploratory full diagnostic run.
