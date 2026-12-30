# Does the apparent contrast loss survive failed tests?

**From day 10 to day 18, yes. From day 13 to day 18, the direction depends on how failed tests are handled.** Keep the same eight returning EAU eyes of four mice. The [reported numeric medians](README.md) rose from 5.555% on day 13 to 25.525% on day 18, but only two eyes had numbers twice. Here the endpoint is the median of eight within-eye changes, later minus earlier. A positive change means more contrast was required.

## What a failure tells us

The [Kiel appendix, PDF p. 84](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=84) defines 999 as no detection at 99.72%, the instrument maximum [on p. 21](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=21). Code 777 means untested. No returning eye had a 777 on these dates. The eight eyes had zero, six and two failures on days 10, 13 and 18 respectively. **Every failure in this subset coincided with acuity below 0.061 cycles per degree.** The [study, pp. 39–40](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=39) says contrast could not be determined below 0.122. Two readings are therefore useful.

* **Ranked failure** treats 999 as right-censored above 99.72 on an extended task score. Moving from failure to a measured score counts as better performance. No possible physical threshold beyond the display range is asserted.
* **Unknown** leaves 999 unordered with respect to every measured value. This permits failure due to insufficient acuity alone. An untested eye would always be unknown.

## Median paired change in percentage points

| Interval | Failure rule | All eight eyes | Envelope after omitting one mouse |
|---|---|---:|---:|
| 13 → 18 | Ranked | ≤ −13.275 | ≤ −1.280 |
| 13 → 18 | Unknown | Either sign, ≤ +47.785 | Either sign, ≤ +70.270 |
| 10 → 18 | Ranked | +41.375 | +16.565 to +65.140 |
| 10 → 18 | Unknown | +5.885 to +41.375 | +0.855 to +65.140 |

**Day 13 reference.** Under the ranked rule five eyes improve, one ties and two fail twice, leaving their directions unresolved. Four of the five improvements are newly measurable eyes. Three of those four have lower composite fundus grades. Neither eye with two numeric values has a lower grade. This cannot quantify recovery of contrast sensitivity independent of acuity.

**Day 10 reference.** Five eyes of three mice have higher measured thresholds. Two more go from measurable to failed and one ties. Even leaving both failures unknown, the middle pair of ordered changes stays positive on average. All eight fundus grades rose over this interval. A day 13 grade comparison would answer a different question.

**Lower limit check.** The table uses numeric scores as printed. Allowing 3.42%, the [lowest listed level, p. 23](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=23), to lie anywhere from 0 to 3.42 leaves all four full-roster bounds unchanged. Two of four mouse omissions now allow either sign for the day 13 ranked result (upper +0.430) and two allow either sign for the day 10 unknown result (lower −0.855).

## Reproduction

For each eye subtract the earlier upper endpoint from the later lower endpoint, then the earlier lower from the later upper. Take the median separately over the eight lower and eight upper differences. This works because the median is monotone in each eye's change. Repeat after dropping each distinct mouse with both eyes. Unknown task scores range from zero upward. The ranked calculation uses 99.72 as a conservative lower limit. Neither assigns a ceiling. A one-sided bound has no finite lower endpoint in this model. These are coding limits for four returning mice, without a sampling or causal interpretation.

Run `python -B -S contrast.py` for frozen aggregates or `python -B contrast.py --pdf Stoecker.pdf` with pypdfium2 to verify the [original document](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf) and recompute every interval. The [script](contrast.py) uses the [existing reader](check.py) and emits only aggregates.
