# One animal, two eyes and four choices of starting date

**The same two eyes can give either zero or two declines in vitreous grade before the same central retinal finding.** In [Schalken et al., British Journal of Ophthalmology 1989](https://doi.org/10.1136/bjo.73.3.168), only one of four monkeys, L77, has multiple listed clinical dates. Each side is identified in both clinical and terminal tissue tables. Neither side has an earlier tissue grade.

## Which dates count?

[Tables 1 and 2, printed page 169](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/a8e3/1041684/38ac3e4b4f9b/brjopthal00595-0011.png) give both vitreous grades as **1+** at day 70. Both anterior chamber grades are zero. Searchable text encountered during review misread the vitreous scores as zeros and shifted some tissue cells. The scanned page controls.

| Start → day 70 | Eyes with a vitreous decline | Ties | Increases | Decline and high terminal central retinal grade | Decline and high terminal peripheral retinal grade |
|---|---:|---:|---:|---:|---:|
| 24 → 70 | 0 | 1 | 1 | 0 | 0 |
| 41 → 70 | 2 | 0 | 0 | 2 | 0 |
| 48 → 70 | 2 | 0 | 0 | 2 | 0 |
| 55 → 70 | 0 | 2 | 0 | 0 | 0 |

The two vitreous grades fall together from day 48 to 55, then remain unchanged to day 70. The authors selected illustrative days. Even adjacent listed dates need not be consecutive scheduled examinations. These are four overlapping windows in **one animal**. The decision for a retrospective review is to identify the scheduled window and retinal region before checking grades. Choosing an earlier maximum answers a different question from comparing the two latest observations.

## What is actually linked?

* Table 2 grades 3+ and 4+ jointly indicate marked infiltration with tissue damage. Both day-70 central retinal readings lie in this range and both peripheral retinal readings are 1+. [Page 171, regression stage](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/a8e3/1041684/4c321a68bea4/brjopthal00595-0013.png) describes photoreceptor damage in L77. The grade combines inflammation and damage. A lower category cannot rule out every injury.
* Across all **eight** terminal eye records, the high category occurs centrally in three and peripherally in four, with six in either region. The one eye high in both, L76 left, has an explicit unreadable vitreous entry. Requiring a readable vitreous would leave five of seven high in either region and zero high in both. The four animals end on different days. These counts illustrate coverage only.
* L77 right at day 41 has vitreous grade 4+. The rubric includes a blocked fundus view at that grade. The clinical score therefore cannot serve as an independent clarity measure. A readable vitreous score also cannot certify retinal visibility. Missing and measured-zero scores remain separate.

**Limits.** The data support declining clinical grades followed by terminal evidence of injury in the same eyes. No observation dates the injury or establishes that it worsened. Q1 needs repeated separate injury scores, Q2 needs independently assessed field visibility and masked rereading, and Q3 lacks repeated absolute ERG data. No frequency or causal inference follows.

Replay with `python -B -S terminal.py` here, using Python 3.10+ and the standard library. Optional `--pages PATH` checks SHA-256 for the two linked scans saved as `169.png` and `171.png`. The script verifies arithmetic and transcription consistency. Reading the tables is manual. Only factual annotations and original calculations are distributed.
