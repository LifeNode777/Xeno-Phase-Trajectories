# When Ordinary Motion Looks Like an Intervention

**The result:** After a change in forcing, the deformation segment usually looked less like the reference than ordinary Duffing motion did. But ordinary motion sometimes produced the larger difference. That makes deformation worth keeping as a measurement, not as proof that an intervention took place.

## From one pair to 32 triplets

We started with two identical Duffing runs and changed the forcing in only one at sample 400. We examined both runs in the same two windows, ending at samples 1380 and 1734. Of the four episode components, deformation gave the largest shape difference in both windows. The beginning of the episode looked much more alike. Relaxation was the most sensitive to where we stopped measuring.

Then we made the comparison harder. Each of 32 new triplets contained a reference run, an untouched comparison run and a switched comparison run. Both comparison arms allowed the same range of variation in starting conditions and random disturbances. Only the switched arm changed its forcing, from 0.30 to 0.65 at sample 400. For each arm we measured how far its deformation shape was from the same reference.

| Window | Median distance: no switch | Median distance: switch | Switch farther from reference |
|---|---:|---:|---:|
| 400–1380 | 0.080 | 1.158 | 30/32 |
| 400–1734 | 0.135 | 1.230 | 31/32 |

The switch ranked farther from the reference in **30 of the same 32 triplets in both windows**. But the score ranges overlapped in both. In triplet 10, the untouched run scored higher than the switched run at both endpoints. No single threshold on this distance perfectly separates even these runs.

## What this changes for VoidProbe

Triplet 10 is the most useful result. Over the full short window, the switched run departed more from the reference in the raw signal. In the deformation segment, its *normalized shape* was closer to the reference. Those are different measurements on different spans. The next test is to put both on **the same span** and compare raw signal difference, shape distance, and the two together on fresh data. If shape recovers cases the simpler measurement misses without adding control errors, it earns a role in the decision. If it does not, it remains a way to describe the episode.

We supplied sample 400 to the analysis. This is a fixed-window Track A result on synthetic Duffing data, **not a blind onset result or a classification accuracy**.

## Reproduce

The accompanying archive, `VoidProbe_Track_A_32_Duffing_Triplets.zip`, includes the raw traces, paired scores, summary, and `run.py` (NumPy and Matplotlib). The companion plot shows every paired comparison, including the reversals.
