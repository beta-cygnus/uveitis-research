# When does a second strength change the answer?

**If the direction of the input change is uncertain, two endpoint peaks can rule out a fixed scale even when the middle peak is unchanged. The [opposite-scale example](../Simulation.md) shows why the direction of a change can still be unresolved.** If input can only stay level or increase, the high peak alone gives exactly the same robust rejection boundary in this example. The middle peak adds no further separation on this invented family.

This exploratory calculation uses no animal observations. Generate earlier responses F(s) = s/(1+s) at s = 0.1, 1 and 10, and later responses g F(qs), with q in [1,2]. Use g = 0.75 for a simulated response-scale loss and g = 1 as a control. The alternative explanation fixes gain at 1 but may choose **any** shared positive nondecreasing curve and another input factor p. Test p in [1,2] or [0.5,2]. No optical estimate follows from a grade.

## Example and counterexample

* **q = 2.** The later/earlier ratios are 11/8, 1 and 11/14. The reference is unchanged before errors. At 5% error every allowed reference reading misses a 20% decline flag. The endpoints still reject gain 1 for **every** allowed realization, even if the alternative can dim or brighten. A single high peak could be explained by dimming.
* **q = 1.25.** The reference ratio is 5/6. Even perfectly measured data admit gain 1 when dimming is possible. With the [extra log-slope cap K = 1](../Slope.md), p from 1/2 through 55/72 still works. Allowing only nondecreasing input rules this explanation out.

## Which changes are hidden?

Let every observed peak equal its true peak times a factor between 1−e and 1+e. Use the same allowance at both visits **and** in the alternative fit. Allow every joint error pattern within the bounds. The example flag triggers for a measured ratio ≤0.8. It has no physiological calibration.

These intervals of **generating q** require both a missed flag and rejection of gain 1 for every permissible set of readings. Endpoints marked with parentheses are excluded. Values are rounded for display.

| e per reading | Alternative p in [1,2] | Alternative p in [0.5,2] |
|---:|---:|---:|
| 0 | (1.14286, 2] | (1.37931, 2] |
| 2.5% | (1.27626, 2] | (1.54685, 2] |
| 5% | (1.43590, 2] | (1.73810, 2] |
| 6% | (1.50890, 2] | (1.82222, 2] |
| 6.1% | (1.51653, 1.87605) | (1.83089, 1.87605) |
| 6.2% | (1.52422, 1.73788) | Empty |
| 10% | Empty | Empty |

## Why there is an exclusive boundary

Write h = (1+e)/(1−e). Let L, M and H be the true low, middle and high ratios for gain 0.75.

```text
L = 33q/[4(10+q)]     M = 3q/[2(1+q)]     H = 33q/[4(1+10q)]
```

The measured middle ratio ranges from M/h to M h. A missed flag is guaranteed if M/h > 0.8, possible if M h > 0.8. An apparently unchanged reference is possible when M h ≥ 1. Requiring absolutely no measured fall in every realization leaves only q = 2 and e = 0.

To refute robust rejection it takes just one set of readings consistent with both explanations. True values T and alternative values A admit a common reading exactly when T/h ≤ A ≤ T h. Thus a reversed pair of true peaks with ratio R can meet in the alternative when R ≤ h². Taking running maxima of the lower limits proves sufficiency for all ordered pairs, including ties, as in the [independent sweep](../Checks.md).

For this family, different nominal strengths stay ordered and L ≥ M ≥ H. For p > 1 the worst inverted ratio is 1/H. For p < 1 it is max(1,L). At p = 1 both inequalities apply. The best available obstruction R is therefore 1/H if input cannot decrease, or min(1/H, max(1,L)) if it can. The high peak alone gives R = 1 in the latter case.

**Robust rejection requires R > h².** The supremum for e is (√R−1)/(√R+1), with equality admitting an alternative. If R = 1 even zero error fails to reject. For uncertain direction the maximum supremum is approximately **6.129274%** at q ≈ 1.833442, where 929q²−1616q−160 = 0. For q = 2 it is about 6.02176%. If each strength instead has an identical multiplicative error across visits, the paired ratios stay fixed. With the original fitting rule, R > h then suffices and is necessary for guaranteed rejection, since a zero-error realization is allowed.

At 5% error and uncertain direction, the exact cutoff is q > 5880/3383. More generally, in this direction-uncertain case robust rejection already implies a missed flag. It requires L > h², and M²/L ≥ 8/11 over [1,2], so M/h > √(8/11) > 0.8.

Run `python -B -S validation/profiles/frontier/frontier.py`. The [script](frontier.py) prints exact q intervals and compares 2,304 synthetic cases against the [profile solver](../profile_bounds.py) and the optional slope cap. It constructs a common reading for every compatible case. On this grid K = 1 preserves the rejection decisions. The calculation tests one assumed response family. Model incompatibility cannot separate technical gain, physiology or injury.
