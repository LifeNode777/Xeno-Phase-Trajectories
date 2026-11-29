# VoidProbe After Onset Detection: Why We’re Opening Track A

![XPT_Track_A_opening_xD](../../img/XPT_Track_A_opening_xD.png)

Suppose we give both detector candidates the same signal and both correctly identify sample 400. That is exactly when we changed a parameter in the simulated system. Gate 1 counts both estimates as hits. Now we want to describe how the change unfolded. One algorithm follows the episode to sample 1380. The other follows it to sample 1734. **Will they recover the same geometry from the same event?**

In our first exploratory test on the Duffing oscillator, **changing the endpoint reduced the number of components classified as stable from four to two**. That makes Duffing a good place to begin Track A while work on Gate 1 continues.

## What we found

The Duffing oscillator gives us two things we know in advance: the equation governing its motion and the exact moment when we change the forcing. We can return to the same recording and ask which features of the result come from the motion itself and which depend on how we measure it.

We used eight trajectories. For each one, we fixed the start of the episode at sample 400, used two historical XPT methods to estimate where it ended, and passed both sets of windows through the same geometry analysis. With the longer windows, all four components met the stability criteria. With the shorter windows, *onset* and *deformation* remained stable, while *relaxation* and *new regime* fell below the criteria. This comparison across eight realizations leaves open which endpoint better captures the oscillator’s physical relaxation.

The surprise is what happens at the beginning. The historical procedure defines the *onset component* as the first 15% of the episode. If the episode runs from sample 400 to about 1380, that component spans roughly 147 samples. If it runs to about 1734, the same component spans roughly 200. **Choosing where the change ends changes which samples we use to describe how it began.** Gate 1 can correctly identify sample 400 in both cases and give us the same timing score.

## How we’ll test it

First, we’ll repeat the comparison on fresh Duffing trajectories. For each recording, we’ll keep the start fixed and compare three endpoints: one from each historical method and a third set a fixed time after onset. Then we’ll reverse the test, keeping the endpoint fixed and moving the start. This will show us **which components remain stable under small changes in the boundaries** and whether dividing an episode into fixed percentages is a sound choice for future work.

The second experiment addresses selectivity, the central question in Track A. We’ll start two oscillators from the same initial state. We’ll change the forcing in one and let its twin continue undisturbed. Then we’ll examine both in matching windows. Our earlier comparison with a phase-randomized version of the signal tested whether the procedure could recognize structure present in the original. **The untouched twin poses a harder question: can ordinary, ordered motion produce the same four-component signature even when we change nothing?**

## What this gives both Gate 1 detector lines

The GPT/Qwen locator looks for errors in short-term forecasts of the trajectory’s motion. The Grok locator tracks changes in the spacing between neighboring states along the trajectory. Both teams can continue improving timing accuracy and controlling false alarms. Track A gives them a common test of what happens **after** they locate the onset. Once the candidates are ready, we’ll take the onset estimate from each and apply the same endpoint rule and geometry analysis to both. We can then measure whether a difference of a few samples between locators matters to the final VoidProbe reading.

If the result depends mainly on where the window ends, we’ll revisit how we define relaxation and divide the episode. If the four-component signature appears just as often in the untouched twin, we’ll narrow what we claim that signature can tell us. If the result holds when the boundaries move and distinguishes the intervention from the control, we’ll have grounds for a harder test on the Rössler system. **Each outcome points to a different design decision. That is why we’re opening Track A now, alongside Gate 1.**
