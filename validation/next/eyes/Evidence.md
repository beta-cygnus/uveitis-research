# Can one B-scan account for the apparent increase?

**Yes.** [Gutowski et al., OCT methods and Table](https://pmc.ncbi.nlm.nih.gov/articles/PMC5361579/) report three optic-nerve-centered vitreous B-scans per observation, with 200 B-scans in the retinal image volume. The table gives means. The [paired records](README.md) do not specify the three individual counts or establish that each section is matched across days.

The largest later count would be useful to keep alongside the mean. For EAU 2, whose mean rose from 4 to 62, **one of the three later scans would have to supply at least 29/31 of the later total** to permit only one increase among matched scans. The same threshold applies if deleting one matched pair can erase the aggregate increase. The table cannot tell us whether the largest scan reached that threshold.

## Counterexamples and what would rule them out

These are arithmetic witnesses, **not** recovered counts. Assume the printed means are exact and the three positions are matched.

* EAU 2 could read (4,4,4) then (4,4,178). Only one scan has changed. The smaller maximum compatible with just one increase is 174, attained with (6,6,0) then (6,6,174).
* EAU 1 could read (47,47,20) then (47,47,47). A single position accounts for the entire increase even with **equal** later counts. Moreover, the source flags vitreous consolidation at the later visit. This example is conditional on treating its printed count as comparable.

For early and late matched counts x and y, define an excess by y > r × x. The factor r is an illustrative **per-position** cap on the combined change in effective sampled field and detection with unchanged local burden. At r = 1 this is a simple count increase. A multiplicative model rules out new additive background and cannot explain a positive y from x = 0 without an excess. No cap or detection rate is estimated.

| EAU 2, cap r | Minimum largest share, exact printed means | Minimum largest share, means rounded to nearest integer |
|---|---:|---:|
| 1 | 29/31 (93.55%) | 172/185 (92.97%) |
| 2 | 27/31 (87.10%) | 159/185 (85.95%) |
| 4 | 23/31 (74.19%) | 133/185 (71.89%) |

Below the indicated fraction, at least two matched positions must have excesses and dropping any one pair still leaves a total excess. At or above the fraction, this guarantee based on an upper bound alone is lost. Equality decisions use fractions. Neither a particular maximum nor any distribution across slices is assumed.

## Without exact registration

If two positions are common and the third is replaced, one static configuration (4,4,4,178) can give the two EAU 2 means simply by exchanging the third and fourth positions. This illustration assumes those four positions are admissible, which cannot be determined here. If a known largest share is strictly below the table's boundary, dropping any one earlier and any one later position still leaves a total excess. Thus **two** confirmed common positions would suffice to force an excess somewhere among those two, though the actual matching remains unknown. With no confirmed common positions even equal counts within each trio can coexist with a completely unchanged spatial pattern. Three selected slices cannot establish change across a whole volume, and repeated adjacent appearances need not correspond to distinct objects.

## Exact check

With integer totals E and L, let M be the largest later count. To erase a total excess after deleting one pair requires M ≥ L − floor(rE) and M ≥ ceil(L/3). These bounds are jointly sharp. Put zero earlier counts on the deleted position, M later counts there, and split the remaining totals across the other two. To allow at most one local excess we additionally need

```text
L ≤ M + max over i=0..E of [min(M, floor(ri)) + min(M, floor(r(E−i)))].
```

This is sufficient because any integer sum up to the two capacities can be split between those scans. Moving the earlier budget away from the one unrestricted scan can only increase capacity. The two tests give the same reported fractions here. Rounding permits each total to be three times the mean plus −1, 0 or 1. Minimize the actual share M/L over all nine combinations.

Run `python -B -S leverage.py` from this folder. It reads [observations.csv](observations.csv), omits the unresolved 0/0 pairs, and checks the formulas against exhaustive tiny allocations. The two-eye sensitivity is post hoc. Preserve section identifiers, scan counts and consolidation flags when reviewing an existing archive. [Source and credit](README.md) · [Gutowski et al., 2017](https://doi.org/10.1167/iovs.16-20824), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
