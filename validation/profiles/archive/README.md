# Check existing ERG profiles against a two-visit archive

Can the recorded peaks be explained by a common change in effective input with an unchanged vertical response scale? Check how many eyes have comparable evidence **before** interpreting a model failure. This optional offline command uses authorized, coded animal records. It produces aggregate counts only. Keep the source files and results locally. Small cells may still disclose information.

## Fictional example

From the repository root, use Python 3.11 or later and its standard library.

~~~text
python -B -S validation/profiles/archive/check_profiles.py window/fictional validation/profiles/archive/fictional.csv --days 7,14 --endpoint DARK_B --strengths 0.1,1,10 --reference 1 --qmin 1 --qmax 1 --error 0
python -B -S validation/profiles/archive/test_archive.py
~~~

The [invented peak series](fictional.csv) extend the [fictional archive](../../../window/README.md). Here the reference is assigned to linear strength 1, with error and horizontal change set to zero. These are arithmetic examples without biological calibration.

| Scope | Roster | Untested | Tested | Order fails | No scale fits | Other scale only | g = 1 possible |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 16/8 | 12/7 | 4/3 | 1/1 | 1/1 | 1/1 | 1/1 |
| Corroborated rise with vitreous fall | 4/4 | 3/3 | 1/1 | 0/0 | 0/0 | 1/1 | 0/0 |

Each cell gives **eyes / distinct animals**. An animal may have one tested and one untested eye. Never add the animal counts across categories. In the subgroup, an endpoint mismatch, inadequate recording quality and absent evidence each leave one eye untested.

In this invented example, allowing q from 0.5 to 2 instead makes g = 1 possible for three of four tested eyes, including the single tested subgroup eye. The within-visit failure remains. The change in conclusion comes from the assumed range alone. On a real extract, freeze the assumptions in advance.

## Local input contract

1. Follow the [two-visit protocol](../../../window/Protocol.md) on a fixed local copy. Use its roster, scores, views and ERG formats. Leave filled, carried-forward or unverifiable grades blank and keep the original values separately. Missing optional views prevent subgroup confirmation. Missing optional ERGs prevent profile testing. Select the visits, same field, readers, endpoint, quality criteria, strengths, allowed q range and fractional error before comparing eyes. Grade thresholds default to one point. Use --v-drop and --s-rise for integers 1–4.
2. Supply a separate unquoted ASCII CSV with this exact header. Use LF or CRLF, no spaces, BOM or blank lines. Limit 6,000,000 bytes and 50,000 data rows. Order is immaterial.

~~~text
study,animal,eye,day,trace,endpoint,strength_cd_s_m2,amplitude_uv,quality
~~~

3. Enter one row per available strength, eye and visit. Repeat the exact study, animal, L/R side, day, **reference trace key and reference endpoint code** from the corresponding window record. Here trace is a foreign key to that visit's single reference recording. Keep the original local series-to-trace map. Other strengths may come from separate recordings. The software cannot verify membership from a copied trace key or an equal amplitude. **Stop if the original records cannot establish membership, side or comparability independently.**
4. Use a single increasing list of 2–16 positive linear strengths in cd·s/m² at both visits, never dB. The reference must be one listed level. Verify one waveform, adaptation condition, amplitude convention and comparable acquisition and recording quality. At the reference level the measured magnitude in µV must match the original ERG value exactly, with no new rounding. All levels including both references must be positive and marked good. Grade quality independently at each strength as good, poor or unknown. A blank amplitude requires poor or unknown. Omit absent readings. Keep actual numeric zeros and explicit recordability statuses distinct in the original files.
5. Use plain ASCII decimals with up to eight whole and six fractional digits, a whole part and no unnecessary leading zeros. Require 0 < qmin ≤ qmax and error in [0, 1). Use 0.05 for 5%. These are assumptions for a [conditional model](../Method.md), with no slope bound. A grade or visibility change supplies neither a light ratio nor a measurement error.

## What to review

The JSON scopes are **all** and **corroborated_fall**. The latter requires a recorded vitreous fall and structural rise at their chosen thresholds, matching clear fields and a qualifying rise from each of two masked readers. No direction of the fundus sum or single-strength ERG decline is required. Each eye enters once per applicable scope. The two scopes overlap.

* Invalid input, out-of-roster keys or dates, trace reuse across eyes or visits, duplicate or extra strengths and mixed studies stop the command. Resolve source discrepancies before analysis.
* For each eye, untested_reasons records the first applicable reason in this order. A mismatch covers conflicting endpoints, trace keys or numeric reference amplitudes. Quality covers failed or unknown acceptance and non-measured reference status. Zero covers a measured zero at either reference or any supplied strength. Missing covers remaining absent anchors or incomplete grids. The reason hierarchy gives precedence to known problems even when another value is absent.
* Independently, level_status counts omitted or blank supplemental measurements as missing and numeric zeros separately for each visit and strength, before any quality or match filter. Consult the window report for individual reference status categories. Neither report imputes peaks.
* Among tested eyes, order_failed means a rising response already fails within a visit. no_scale means no positive common vertical scale works after that check. other_scale_only excludes g = 1 while allowing some other scale. fixed_possible permits g = 1, possibly alongside other scales. Each eye has its own feasible parameters. An empty tested subgroup supports no profile conclusion.
* **other_scale_directions** partitions only the other_scale_only eyes. In all_below_one every feasible g is below 1. In all_above_one every feasible g is above 1. In both_directions some values below and some above 1 work while 1 itself fails. The counts use the exact union across allowed q values. Fixed-compatible, incomplete and failed profiles never enter these three subsets. In the table above, the one other_scale_only eye admits only g = 0.8.

### Why a direction can be ambiguous

In a separate [invented test](test_archive.py), at strengths 0.1, 1 and 10 the earlier amplitudes are (42, 231, 420) µV and the later ones (57.75, 231, 330) µV. The reference reading at 1 is unchanged. With 5% error and q from 0.5 to 2, the exact allowed scales are **[209/420, 33/38] ∪ [209/168, 30/19]**. The gap excludes 1, yet both directions remain possible. Restricting q to [1, 2] leaves only the lower interval. Restricting q to [0.5, 1] leaves only the upper interval. With the original q range, increasing the error to exactly 12% admits g = 1. The example shows why a direction claim depends on externally justified assumptions.

A fit cannot establish that light transmission changed. A failure can reflect mismatched recording conditions, an inappropriate response segment or poor assumptions. It cannot identify tissue loss, localize a lesion or establish a cause.
