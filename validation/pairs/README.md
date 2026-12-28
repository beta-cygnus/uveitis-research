# Can the public volumes recover Bristol’s 95 registration pairs?

**No verified mapping.** The [2024 Bristol thesis, chapter 3](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=70) describes 95 pairs from 32 mice and 43 considered suitable. The [ICIP 2022 author manuscript, §3](https://arxiv.org/pdf/2203.00069v1#page=5) reports 31 successes among 43 evaluated pairs, based on visual assessment, and says precise control points were unavailable. Neither result identifies which eyes, dates or fields correspond to those outcomes. The 52 excluded pairs have no demonstrated registration result.

## Count each distinct-day comparison once

One key is experiment + mouse code + side. Within a key with k listed visits there are k(k−1)/2 unordered comparisons and k−1 consecutive *observed* pairs. Missing intervening dates can still separate those observations. The [public Bristol directory](https://data.bris.ac.uk/datasets/ypfrg4sz8jwi2ehjqjubbq526/) gives this upper limit on comparisons from distinct direct folder labels.

| Experiment | Volumes | Eye codes | Repeated eyes | From baseline | Consecutive observed | All dates |
|---|---:|---:|---:|---:|---:|---:|
| TX12 | 67 | 29 | 25 | 38 | 38 | 53 |
| TX13 | 46 | 22 | 17 | 23 | 24 | 31 |
| Combined | 113 | 51 | 42 | 61 | 62 | 84 |

There are 26 experiment-qualified mouse codes, 23 contributing repeated eyes. The paper lists days 0, 2, 7 and 14. The [archive description](https://data.bris.ac.uk/datasets/ypfrg4sz8jwi2ehjqjubbq526/README.txt) permits 6 or 7. TX12 uses day 6 and TX13 day 7. Keeping only the four literal paper dates leaves **49** comparisons. These are possible label matches. Shared volume geometry, repeated codes and calendar dates do not establish comparable fields.

## Why even matching 95 would be misleading

* Treating seven nested day-14 image sets as additional independent volumes with parent identities yields 94 comparisons. Overriding one disputed C2L folder with its C1L filename stem adds a day-2 comparison and yields **95**. Both steps are unsupported. Two other folders, TX12 day 14 E4R and TX13 day 7 B3L, share all 512 published checksums by position.
* [Mellak’s classification toolbox](https://doi.org/10.5281/zenodo.7991552) also has **95** day-14 rows across splits. They repeat 19 follow-up labels five times each. Only four of those rows even align the same experiment, mouse and side. Across all 325 rows only six align. The toolbox adds 34 TX15/TX22 names to 60 shared volume names. A hypothetical union with Bristol gives 96 comparisons from 29 contributing mouse codes. No registration outcomes are attached.
* The earlier local OCT pilot selected 19 primary, 14 fellow-eye and 15 other baseline comparisons. These are analytical selections. Separate [OCT2Confocal](https://data.bris.ac.uk/datasets/1hvd8aw0g6l6g28fnub18hgse4/ReadMe.txt) matches involve different modalities and unresolved day-25 versus [day-24 timing](https://doi.org/10.1017/S2633903X24000163). [GPOreg landmarks](https://github.com/xintian-99/GPOreg) refer to FIRE.

**Stop before linking grades.** The Bristol catalogue lists TIFFs and a README. No public pair register or eye-linked landmark file was identified in these sources. A valid check requires an existing reference/moving-volume key with side and actual day, eligibility including excluded pairs, registration outcome, and separate field judgments at both visits. A failed alignment alone cannot classify a lesion as absent, hidden or new.

## Replay

Use `python -B validation/pairs/pairs.py` for aggregate arithmetic. For the full audit add `--catalog PATH` pointing to the original Bristol JSON (bytes 7852–21948165 inclusive of the [public ZIP](https://data.bris.ac.uk/datasets/tar/ypfrg4sz8jwi2ehjqjubbq526.zip), retrieval optional). The [checker](pairs.py) verifies the precise digest. Optional `--toolbox PATH` reads only folder CSVs from the original [Zenodo ZIP](https://zenodo.org/api/records/7991552/files/Mellak/Toolbox-for-the-analysis-of-3D-OCT-images-of-murine-retina-v.0.0.1.zip/content). Local project checks used `--indexes DIR` for the 113 cached folder listings and `--pilot DIR` for the previous OCT-Pilot package. No network or image reads. Python 3.10+ standard library.

Derived catalogue counts from Lindsay Nicholson and Amy Ward (2023), [3D OCT Images of Murine Uveitis](https://doi.org/10.5523/bris.ypfrg4sz8jwi2ehjqjubbq526), University of Bristol. Contains information licensed under the [Non-Commercial Government Licence v2.0](https://www.nationalarchives.gov.uk/doc/non-commercial-government-licence/version/2/). Classification file counts from Youness Mellak (2023), [toolbox v0.0.1](https://doi.org/10.5281/zenodo.7991552). No original files included.
