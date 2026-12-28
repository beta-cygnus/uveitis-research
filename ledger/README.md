# What an older rat study can establish

**Inflammation had settled in one named rat, yet its electrical response was still abnormal and parts of its photoreceptor layer were damaged.** This is a historical counterexample to assuming that improvement on one measure guarantees recovery on the other two. Its scope is one animal in one report. It supplies neither a numerical eye-level prediction set nor a frequency estimate for other studies.

## What the paper actually links

[Stanford and Robbins, 1988](https://doi.org/10.1136/bjo.72.2.88) report three series in rats. The [archived article](https://pmc.ncbi.nlm.nih.gov/articles/PMC1041378/) describes recording each eye on p. 89. The displayed curves have animal labels. The authors give no usable side key for pairing the illustrated curves with tissue sections. [Our transcription](anchors.csv) keeps the two relevant series separate.

* **Series I, day 37.** The paper describes bilateral disease in E2 on day 16 and an electroretinogram (ERG) that improved but remained below normal as the disease settled (p. 90). The assignment of tissue damage to E2 depends on the explicit reference to Figure 6 on p. 91 and its caption on p. 93. Some areas look relatively preserved. There is no numerical zero grade at day 37. E1 still had active inflammation and focal loss. E3 had earlier vitreous cells and no reported terminal structural abnormality.
* **Series III A, day 120.** On p. 93, three rats with bilateral disease by day 28 had absent ERG responses and complete photoreceptor loss at day 120. Two without disease observed by day 28 had depressed responses and focal loss. The authors saw no persisting inflammatory cells in any eye at the endpoint. These are two joint categories in five rats. No individual identifiers, grade trajectories or unaffected comparison animals are supplied in that contrast. Absence of observed disease by day 28 does not describe the intervening 92 days.
* Series II selects on ERG response. Series III B has conflicting sample counts on pp. 89 and 93 (11 + 4 versus 10 + 5) and a different calendar. Neither enters these calculations.

## Checking the plotted example

The [post hoc plan](PLAN.md) was written after reading the authors’ conclusions and before measuring the print. Figure 1 plots one control and E1–E3 on five selected days. We measured the printed excursion from the lower edge of the first trough to the upper edge of the next peak. E2 heights were 177, 31, 50, 59 and 135 native scan pixels on days 6, 18, 26, 34 and 37. The displayed control at day 37 measured 254 pixels. The first day shown was already within follow-up.

| Printed height difference | Pixels | One stroke per edge | Two strokes per edge |
|---|---:|---:|---:|
| E2 day 37 minus day 18 | +104 | 60 to 148 | 16 to 192 |
| E2 day 6 minus day 37 | +42 | −2 to 86 | −46 to 130 |
| Displayed control minus E2, day 37 | +119 | 75 to 163 | 31 to 207 |

**The plot supports a rebound and a gap from the illustrated control. It cannot resolve the shortfall from E2’s own first displayed visit under these stresses.** The graph carries a single 300 μV vertical marker. Ratios or differences interpreted as signal changes would require comparable recording and plotting gains. We keep the results in printed units. A lone control trace cannot establish a normal range.

The scan is a 4,248 × 5,886 bilevel page. [traces.csv](traces.csv) uses native pixels from its upper left. The extraction searches fixed windows for neighboring ink pixels and uses a quiet tail segment to estimate stroke thickness. The largest median thickness among the 20 windows is 11 pixels. Perturbing each extreme by up to `r` pixels changes a height difference by at most `4r`. The ranges are deterministic allowances, without statistical coverage or protection against variation in recording conditions. On magnified inspection the stimulus arrow touches the E3 day 26 trough, so that height is missing. The day 34 E3 window was narrowed to exclude an adjacent arrow. Neither affects E2.

## Offline replay

From this folder run `python -B traces.py` with Python 3.10 or newer. This rechecks the displayed differences, support totals and the [search ledger](SEARCH.md). For an optional scan replay use `python -B traces.py --pdf PATH_TO_PDF`. It was tested with pypdf 6.21.4 and Pillow 13.0.0. Add `--write` only to regenerate the local trace CSV. The script does not contact outside services.

The reviewed nine-page [journal article](https://bjo.bmj.com/content/72/2/88) was read in an indexed [print scan](https://artefacts-discovery.researcher.life/full_text_files/DA-2/71/71e5bcb383ef306ea0d43b664a794ce7/full_text/CzQnvpg7FZT_XVHS7MeaZCa2UASpTHKeaY5aFfU4cXw%3D.pdf) with SHA-256 `27bae6d077a67d3eb35b265a6b3cfa00300fd17486e5f9f1a4e7b0886b8896bf`. Other editions may use different images or watermarks and are rejected. The PDF, figures and full texts are excluded.
