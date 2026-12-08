# When Does the Shape of a Signal Help?

In one of the XPT tests, a simulated oscillator changed how it was moving. Measured over the whole stretch of recording, the change was easy to see. Zoom in on the section chosen for closer study, though, and the untouched oscillator actually looked *more* unusual. Which reading should VoidProbe trust?

That case, triplet 10 in the original Duffing experiment, prompted a more useful question. If a simple measurement and a more elaborate one disagree, what happens when we make them look at exactly the same samples? [Original Track A report](https://github.com/LifeNode777/Xeno-Phase-Trajectories/blob/14b3b4a598719f16ec89264418e4aef0e94a15b1/sim/TRACK_A/Duffing_32_Triplets.md)

![XPT_Track-A_duffing](../../img/XPT_Track-A_duffing.png)

## Two ways to look at the same motion

Each trial contained three simulated runs. One served as a reference. Another continued under the same driving force. In the third, the driving force increased at sample 400. Small differences in starting conditions and random disturbances meant that even the untouched run could drift away from the reference.

The first measurement, **RMSE**, compares the recorded values at matching moments. The second compares the **shape** of short stretches of motion after centering, rescaling and aligning them. Imagine drawing the same wave twice, with the second copy twice as tall. RMSE picks up the difference in height. Once the drawings are rescaled, their shapes match.

For triplet 10, the disagreement turned out to have a straightforward explanation. Over the whole short window, RMSE put the switched run farther from the reference. On the exact section used for the shape measurement, RMSE also put the untouched run farther away. **Changing the section was enough to reverse the result, before any shape calculation took place.**

## What happened on fresh recordings

Alarm thresholds were set using 512 calibration trials, with a target of roughly two false alarms per hundred untouched runs. Those thresholds were then frozen for two fresh sets of 512 trials each. A combined rule could flag a run on the strength of either measurement. It had its own calibrated threshold because giving two measurements a chance to trigger also gives ordinary motion two chances to set off a false alarm.

Each entry below shows **changes caught / false alarms**, across 1,024 switched runs and 1,024 untouched runs.

| Analysis window | RMSE alone | Shape alone | Both together |
|---|---:|---:|---:|
| Short | 550 / 18 | 371 / 31 | 516 / 16 |
| Long | 632 / 23 | 379 / 22 | **647 / 23** |

In the longer window, the combined rule caught **27 changes that RMSE missed** and lost 12 that RMSE had caught. The net gain was eight in the first test set and seven in the second, with the same total number of false alarms as RMSE. In the shorter window, combining the measurements cost 34 detections and avoided two false alarms.

There is one more number worth understanding. In the long window, the switched run had a higher shape score than its untouched partner in **979 of 1,024 pairs**. Yet shape alone raised an alarm on only **379 of the 1,024 switched runs**. Both numbers make sense. Picking the more unusual of two recordings is relatively easy when you know one of them changed. Given a single recording and its reference, you have a harder decision. A change can be large enough to beat its partner and still fall well within the range of ordinary motion.

## What this means for VoidProbe

For this particular change in forcing, simple signal difference was the stronger first measurement. Shape earned a place alongside it in the longer window because it recovered cases the simpler measurement missed. The choice of window mattered just as much. Extending it also moved the section being scored, so these results leave open whether the benefit came from watching for longer or from looking at a later part of the motion.

For someone reading a future VoidProbe result, I’d want one thing visible beside any flag it raises: **the stretch of recording that made the difference**. In triplet 10, seeing that stretch was enough to explain a result that otherwise looked contradictory. Here, every measurement had the advantage of knowing the change began at sample 400. Finding that moment from the recording alone remains the separate question for Gate 1.
