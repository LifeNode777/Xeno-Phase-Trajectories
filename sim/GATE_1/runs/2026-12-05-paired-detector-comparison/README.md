# When Did It Change? Four Detectors, Two Oscillators, and No Easy Winner

*Xeno-Phase-Trajectories · VoidProbe · Gate 1 development run*

In one of the earliest XPT tests, a detector found a pattern that looked convincing. The problem was that it found it in the wrong part of the recording. We had changed the simulated system at four seconds, and the detector was describing what happened several seconds later. It had picked up something. It had not answered the question we asked.

This time we gave four detectors the same recordings and asked one thing: **can you tell when the oscillator was disturbed without being told which recording contains a disturbance, or when it happened?** The two simple methods won. More interestingly, the two XPT prototypes lost for opposite reasons.

![Gate 1 comparison: on-time detections and false alarms for four methods on Duffing and Rössler at two noise levels](XPT_Gate1_Paired_Duel.png)

## What the bars mean

We used two simulated oscillators, Duffing and Rössler, at two noise levels. Each panel shows 160 recordings with a deliberate change and 160 controls with no intervention. All four methods got the same inputs. We tuned the prototype thresholds on a separate batch and locked them before this run. The two classical methods used their previously archived settings.

A hit means the detector placed the start within one characteristic period of the actual intervention. An alarm on a control means it reported a change when we hadn't intervened. A detector could also say it didn't have enough information to decide. That's not the same as saying nothing changed, and it doesn't count as a hit. The bars show timely hits; the numbers on the right show false alarms. **Read them together.**

## What actually happened

**On Duffing, the spectral method was already hard to beat.** It placed the start correctly in 155 of 160 recordings at each noise level, without a single alarm on the controls in either condition. On Rössler, the same method hit zero. But a simple method that watches for sustained changes in signal variance, **variance CUSUM**, hit 114 of 160 at lower noise and 100 of 160 at higher noise, with two and zero false alarms respectively. Rössler wasn't invisible. It was invisible to that particular spectral method under these conditions.

**GPT/Qwen mostly declined to answer.** It tries to predict what happens next from similar states it has already seen. In the diagnostic replay, it declined to place the start in 577 of the 640 recordings with interventions because too little of the observed motion had adequate support in its reference data. There's a real design problem there: the very departure we want to measure can take the system outside the part of its motion the detector knows how to predict. That does not make the departure itself a valid alarm. It makes the *moment prediction stops being trustworthy* worth testing separately.

**Grok had the opposite problem.** It accumulates changes in how tightly nearby states cluster. Even at the highest threshold we tested, it raised alarms on 395 of 640 untouched recordings. None of the tested Grok thresholds met the calibration limit for false alarms. Ordinary motion was enough to push the statistic over the threshold, so a crossing on its own wasn't useful evidence that we had intervened.

## What this changes for VoidProbe

For now I'd let the classical methods propose the start in these two systems. I'd keep the geometry as a separate measurement and ask what it can tell us **after** we have an episode to examine. A good timestamp doesn't tell us how the motion deformed or settled. And a good description of that motion can't rescue a timestamp that points to the wrong event.

The next version of either locator has to earn its place by finding events the stronger classical method misses **without paying for them in false alarms**. For GPT/Qwen, I'd record when it loses reliable neighbours and compare those times against both the actual interventions and the untouched runs. For Grok, I'd plot the accumulated score on untouched recordings and find out why it keeps climbing before trying another threshold.

This is a development result for two simulated systems, not a formal Gate 1 verdict or a test of what causes changes in real recordings. But it gives us a practical answer: **we don't need the more complicated method to find the start just because we want a richer description of what happened next.**

[Download the run archive](XPT_Gate1_Paired_Duel.zip) for the frozen settings, trial-by-trial predictions, and code. The tables in the archive show which individual cases each method caught and which it missed.
