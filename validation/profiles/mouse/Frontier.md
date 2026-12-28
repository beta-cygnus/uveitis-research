# A larger imposed loss can be harder to distinguish

**Exploratory extension to the [mouse control plan](PLAN.md).** Of 45 lower-split eyes that excluded an unchanged scale after a digital 25% reduction, **37 allowed it again after a 75% reduction** when either input direction was permitted. In those 37, the fit at the larger reduction requires reversing the input order relative to the nominal strength labels. The choice to show a 75% reduction was made after inspecting results.

This is a test of what a shape comparison can identify. The control recordings come from one strength series per eye. The reverse order is a deliberately permissive alternative, even though the archive labels indicate a tenfold increase. These counts cannot estimate how often light changes or retinal damage occur.

## Same eligible eyes at both reductions

Each overlapping split uses the [four current panels](Source.md), excluding Mdx52. At 10% per-peak error, 119 of 120 eyes fit the unmodified nominal order in each split. Each has 59 mice with two eligible eyes and one with only one eligible eye. The table uses all eligible eyes. Membership is checked separately for each split.

| Unit scale excluded with either input direction allowed | Lower four strengths | Upper four strengths |
|---|---:|---:|
| At 25% reduction | 45 | 0 |
| At 75% reduction | 23 | 116 |
| Excluded at 25%, allowed at 75% | 37 | 0 |
| Allowed at 25%, excluded at 75% | 15 | 116 |
| An exclusion gap exists somewhere as the reduction varies | 111 | 4 |

The 37 lower-split reversals occur in 26 fully eligible mice, 11 with both eyes and 15 with one. The 33 other fully eligible mice had none. The single eligible eye of the remaining mouse did not reverse. If the input cannot decrease, all 119 eyes per split exclude unchanged scale at the larger reduction. Such a restriction in a new comparison needs independent support.

One reproducible lower-split example is DMDnull, derived rank 6, right eye. Its allowed fractions **retained** are approximately [0.193842, 0.514829] or [0.789960, 1]. Thus retaining 0.75 falls in the gap, 0.25 fits, and a fraction below the first interval fails again. A single detection threshold would miss this behavior.

## Why two intervals are enough

Take positive peaks `a,b,c,d` in nominal order. Compare `X=(a,c)` with `Y=(tb,td)` for a retained fraction `0<t≤1`. Assume a common nondecreasing response, unit scale, and relative error `0≤e<1` at every peak. Write `k=(1−e)/(1+e)`. If one input precedes another, their peaks `u,v` must satisfy `ku≤v`. All such inequalities suffice, since the running maximum of the lower response limits then lies within every successive interval. Require the unmodified nominal order to pass first.

The two X strengths differ by 100. Over input factors `0.1≤q≤10`, only two strict orders are possible.

* For `q>1`, the order is `a,tb,c,td`. The new lower limits are `ka≤tb`, `ka≤td` and `kc≤td`. All other constraints follow from the initial pass and `t≤1`. The allowed interval is **[F,1]** with `F=k max(a/b,a/d,c/d)`.
* For `q<1`, the order is `tb,a,td,c`. The remaining constraints are `ka≤td`, `ktb≤a` and `ktd≤c`. The interval is **[L,U]** with `L=ka/d` and `U=min(1,a/(kb),c/(kd))`. This interval is nonempty because the initial pass gives `ka≤d`, `k²b≤d` and `k²a≤c`.
* At `q=1`, both tied pairs must agree within error. This is exactly the intersection of the two intervals. Their union therefore covers the full input range.

Since `L≤U` and `F≤1`, a gap `U<F` occurs exactly when the larger of `a/b,c/d` divided by the smaller exceeds `1/k²`, or 121/81 here. Equality leaves the intervals touching. The forward interval by itself has no gap.

Run `python -B -S validation/profiles/mouse/frontier.py` from the project root. The [checker](frontier.py) compares every positive boundary and a point in each intervening region with the [general solver](../profile_bounds.py), including equal inputs, plus both displayed reductions. It uses exact fractions throughout the decisions. Counts and example bounds are derived from [Liber et al.](https://doi.org/10.12751/g-node.91g71z) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See [data transformations and limits](Source.md).
