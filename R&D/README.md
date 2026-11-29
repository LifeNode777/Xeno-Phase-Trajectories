![XPT research and development](../img/XPT_R&D_1.png)

# XPT — Research & Development

> **What does the XPT detector actually measure?**

We opened this section on 27 September 2026 with that question. Two months later, we can ask it more precisely. Can a detector locate a change when the intervention time is hidden? Once the episode has been located, which features of its geometry survive a different choice of endpoint? Could an undisturbed system produce the same reading?

These questions sit at the center of **VoidProbe**, the instrument-characterization programme for Xeno-Phase-Trajectories. This page connects the project's original observations and hypotheses to the synthetic experiments we can run today.

**Research status · 29 November 2026.** Gate 0 closed as `PARTIALLY_REPRODUCED`. Gate 1 has an operational blind test chamber and an archived classical benchmark. Two XPT onset detectors are in development, both formally `NOT_EVALUATED`. Exploratory Track A work has begun on Duffing. Tracks B and C are planned.

## Where the questions came from

XPT began with a problem of interpretation. An observation can look striking while leaving open what changed, when it changed, and how much of the apparent structure came from the observer or recording channel. The repository preserves the 2 May 2024 observation, the MUFON case 144350 correspondence, and a separate 3I/ATLAS note. The five conceptual dossiers develop hypotheses about coupling, trajectory classes, environmental conditions, regulation and fracture. These materials document the origins of the research and the interpretations proposed along the way. [Case material](../EVIDENCE/) · [Conceptual dossiers](../DOSSIERS/)

A simulated oscillator gives us something the original observations cannot supply: a known intervention and the ability to run the system again without it. We can withhold the intervention time from a detector, compare its answer with the record, and inspect exactly how it went wrong. That is why so much of the R&D now happens in [`sim/`](../sim/).

![Four component geometries](../img/XPT_R&D_2.png)

## September — A detector can pass on the wrong episode

The first amplitude metric failed to separate transitions from noise. A later geometry prototype silently discarded a coordinate. Then a more revealing failure appeared: one revision produced a nominal pass using windows around 8.5–20 seconds even though the controlled intervention occurred at 4 seconds. We withdrew the pass as a scientific result. A separation score could look convincing while describing the wrong part of the trajectory. [September development record](../LOG.md)

The historical v0.8 benchmark divided an episode into four components — *onset*, *deformation*, *relaxation* and *new regime* — and compared their geometry across repeated trajectories and phase-randomized surrogates. The October Gate 0 audit traced the available implementations and result files and closed as `PARTIALLY_REPRODUCED`. The source and payload matter whenever a component result is cited. On Duffing, for example, the historical implementations differ in window selection, embedding delay and the component outcomes they report. [v0.8 contract](../sim/CONTRACT_v1.md) · [Gate 0 audit and manifest](../sim/baseline_audit/)

## November — When did the trajectory change?

Gate 1 turns the timing problem into a blind test. A generator produces observations and retains the intervention time separately. A detector receives the observations and returns an onset estimate, reports no transition, or withholds a verdict. The evaluator checks timing on eligible intervention trials and counts alarms on unchanged controls. The chamber covers two NLSE conditions, Duffing, Van der Pol and Rössler at two noise levels. [Gate 1 chamber](../sim/GATE_1/) · [How to read the experiment](../When_Did_Trajectory_Change%3F.md)

On 20 November, our first GitHub Actions baseline-repair run established a concrete comparison. The spectral method met the `STABLE` timing criteria on both NLSE conditions, Duffing and Van der Pol at both noise levels. On Rössler it scored zero timing hits. The variance CUSUM recovered **72.0%** of eligible Rössler interventions at low noise and **57.5%** at higher noise. The archived predictions let a future candidate identify the particular trials it recovers and the additional control alarms it introduces. [Run summary, frozen configurations, capability matrix and original archive](../sim/GATE_1/runs/2026-11-20-baseline-repair/)

Two detector lines now approach the same timing question from different directions.

| Gate 1 candidate | What supplies evidence of change? | Formal status |
|---|---|---|
| [GPT/Qwen](../sim/GATE_1/GPT_QWEN_line/) | Nearby reference states predict the next six samples. An alarm requires repeated forecast errors from a state with adequate neighbour support. | `NOT_EVALUATED` |
| [Grok](../sim/GATE_1/GROK_line/) | A sliding window measures the spacing between neighbouring states in a delay embedding. A magnitude CUSUM accumulates sustained departures from the reference. | `NOT_EVALUATED` |

The distinction matters on a difficult trace. A trajectory can leave the region where the predictor has enough examples to forecast its motion. That may yield an abstention in the GPT/Qwen line. The same departure might change local spacing enough to give the Grok line a measurable signal. Whether this actually happens is a question for paired trials on identical observations.

## Track A — What did the selected episode contain?

On eight exploratory Duffing trajectories, we fixed the start at sample **400** and changed how the endpoint was selected. The same geometry evaluator classified **four of four** components as stable with the longer windows and **two of four** with the shorter windows. *Onset* and *deformation* retained their status. *Relaxation* and *new regime* lost it.

Even the onset component changes when we move the far end of the window. In the historical procedure, onset occupies the first 15% of the selected episode. An endpoint near sample 1380 puts roughly 147 samples into that component. An endpoint near 1734 puts roughly 200 samples into it. Both measurements start at precisely the same place.

The next experiment will compare endpoint rules on fresh trajectories. A second experiment will start two Duffing oscillators from the same state and change the forcing in only one. Comparing corresponding windows will test whether ordinary, uninterrupted motion can produce the same four-component reading. That is the selectivity question behind Track A. [Why we’re opening Track A](../sim/TRACK_A/Why_We’re_Opening_Track_A.md)

![From synthetic instrumentation toward biological trajectories](../img/XPT_R&D_3.png)

## What comes next

| Research question | Planned work | What the answer would change |
|---|---|---|
| **Selectivity · Track A** | Compare intervened and untouched Duffing twins, then extend testing to competing dynamics and controls. | Establish which systems can mimic a candidate signature and how narrowly that signature must be interpreted. |
| **Sensitivity · Track B** | Vary perturbation strength and duration on specified base systems and measure how much of each perturbation reaches the recorded channel. | Identify where the instrument responds and where the available observation carries too little information. |
| **Stability · Track C** | Reanalyse matched trajectories across embedding dimensions, delays and window choices while recording usable coverage. | Establish which conclusions survive a reasonable change in reconstruction and which depend on a particular configuration. |

The [VoidProbe roadmap](../VOIDPROBE_v09.md) and [working experiment criteria](../sim/EXPECTED_RESULTS_v0.9.md) describe the broader programme. The [project log](../LOG.md) records executions, amendments, negative results and the evidence available for each stage.

## Biological translation and the Human Anchor

The biological research direction asks whether a characterized trajectory measurement could eventually be tested on physiological recordings. The repository already contains notes on ephaptic coupling and phase synchronization, a proposed EEG–HRV measurement protocol, and the Human Anchor framework. Candidate observables include EEG, heart-rate variability and respiration. [Neurobiology and measurement proposals](../NEURO/) · [Human Anchor](../PROTOCOLS/HUMAN-ANCHOR.md) · [Original protocol collection](../PROTOCOLS/)

Transfer would require its own experiment. We would need to name the synthetic capability being carried over, identify an observable that could express it, and specify a control capable of defeating the proposed interpretation. The current experimental results concern synthetic trajectories. The biological hypotheses and observational cases remain open research questions.

![XPT research workshop](../img/XPT_R&D_4.png)

## Working principle

**TRAJECTORY → SIGNATURE → CHARACTERIZATION → FALSIFICATION → EXPERIMENTAL TRANSFER**

A result belongs to a particular implementation, observable, set of windows and controls. Reproducing that result tells us what the procedure does under those conditions. Establishing what the reading means requires an experiment in which a competing explanation could win.
