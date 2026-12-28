# Local two-visit files

Open **Lab report** in [Validation.html](Validation.html). Start from the [fictional files](window/fictional/). Use copies of the [blank headers](window/blank/) for a new review in a separate, authorised folder. The program runs locally. Keep small aggregate results and all original codes at the site. No patient records. Keep the original files unchanged.

Check the original observation flags before copying grades. Preserve any filled score separately and leave that component blank in this extract. A nonempty cell may have been inferred from other dates. Keep unreadable views and missing visits in the roster.

Select two consecutive scheduled days in advance. Enter the day numbers in increasing order, one common ERG endpoint code (reserve `NONE` for no ERG rows) and the minimum changes from the [review form](Review-plan.md). Days must be integers 0–999999. Grade thresholds are 1–4 points and the ERG fall is 1–100 percent. The example settings have no calibrated clinical meaning.

| File | Required contents |
|---|---|
| [roster.csv](window/blank/roster.csv) | Each eligible eye once, including absent visits. Use one study code and consistent, unrelated animal codes. Eye must be L or R. |
| [scores.csv](window/blank/scores.csv) | One row per available eye and day. Enter the original fundus image or image bundle code, vitreous grade and four original component grades. A missing whole row remains in the roster. |
| [views.csv](window/blank/views.csv) | Optional independent field review for each eye and day. Reuse the corresponding image code. Apply a common region code only if the same full grading area is verified at both visits. |
| [erg.csv](window/blank/erg.csv) | Optional numeric ERG results. One trace code per eye and day. Use one endpoint code for the same wave, acquisition, stimulus and adaptation. Give magnitude in µV and technical quality. |
| [erg-with-status.csv](window/blank/erg-with-status.csv) | An alternative to the numeric header. Use this as the ERG file when a source explicitly separates measured, non-recordable and unavailable results. For the command line save this version as `erg.csv`. |

## Input rules

* Keep headers and column order exactly as supplied. Use plain ASCII without quotes, spaces, grouping separators or blank lines. LF and CRLF are supported. Codes are case-sensitive with 1–40 characters. Start with a letter or digit, then use letters, digits, underscores or hyphens. No leading zeros in multi-digit integers. Use unique image and trace codes, without reusing an acquisition across eyes or visits. Up to 25,000 eyes and 6,000,000 bytes per file.
* Use the agreed original 0–4 grade scale, higher worse. Leave missing values blank. The four fundus components are disc, vessels, tissue and structure. Use 5 only for an explicit fundus loss-of-view category. It makes that component unmeasured. Do not enter it for vitreous or reread grades. Supply an image code for any original fundus score.
* For the view use `clear,none`, or `partial` or `lost` with reason `media`, `detachment`, `technical` or `unknown`. A blank region withholds confirmation. Record masking as `yes`, `no` or `unknown`. Keep reader A and B consistent between dates. Only indicate yes for two independent masked readings. Each structural reread is 0–4 or blank. A lost view must have blank rereads. A clear crop cannot certify a whole-eye grade.
* ERG quality is `good`, `poor` or `unknown`. A measured value uses up to eight integer digits and six decimal places. A genuine measured zero is permitted. In the extended header, every row also requires `measured` with an amplitude, `nonrecordable` with a blank amplitude for an explicit source verdict, or `unavailable` with a blank amplitude and poor or unknown technical quality for an attempted trace without a verdict. Never convert failure or non-recordability to zero. Omit the row if no recording exists. With no file use `NONE` as the endpoint.

## Read the result

Reconcile the full eligible roster with the source first. Count clear fields and measured original pairs before interpreting rises. Only comparable clear fields with both masked readers seeing the rise can corroborate it. Check incomplete and mismatched records locally. A qualified ERG comparison requires two accepted numbers at the chosen endpoint and a positive baseline. The per-visit recordability table counts every supplied endpoint together. Use the pair counts for the selected endpoint. Counts of distinct animals overlap between categories.

For more detail see the [full method](https://github.com/beta-cygnus/uveitis-research/blob/main/window/README.md). The separate full-schedule tool uses a different header.
