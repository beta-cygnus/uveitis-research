# Can selective field loss reverse a paired-eye comparison?

**Yes, in a workshop table, even when the surviving regions match within each animal.** This simulation varies which already recorded values remain readable. There is no measured visibility variable.

The [Stanford Nguyen, Do and Or Lab’s ARVO 2026 workshop](https://github.com/arvo2026-workshop/arvo2026-workshop/tree/fd3ef63fdbf4d03c7c47b500b3e5963db52d3f27) describes rat uveitis data. [Step 2](https://github.com/arvo2026-workshop/arvo2026-workshop/blob/fd3ef63fdbf4d03c7c47b500b3e5963db52d3f27/docs/2_Step2_Evaluation_Prompt.docx) describes histology. The teaching materials do not document a primary study identifier, independent grading or how the decimal values were produced. Interpret this as an exercise in field selection. These are paired eyes within 12 animals, with six region names per eye and no visits, damage scores or ERGs.

## A concrete stress test

Take each eye’s mean of its retained field values, subtract the control eye from the treatment eye within each rat, then average the 12 differences. All 144 entries give **−5.8875** in the file’s units. Nine rats have negative differences. The two batch means are −9.65 and −2.12. Omitting any one rat gives −6.86 to −5.07. Assignment to the right eye occurred in four of six rats in batch A and none in batch B. Avoid causal interpretation.

Every fixed region subset applied to all animals kept the mean negative, even allowing different subsets by assignment with the same number retained. Now allow the retained subset to vary by animal and pick the worst cases for the comparison.

| Regions kept per eye | Same region names in both eyes of each rat | Different regions allowed |
|---:|---:|---:|
| 6 | −5.888 | −5.888 |
| 5 | −9.523 to −2.193 | −11.140 to −0.058 |
| 4 | −13.327 to +1.327 | −16.396 to +5.165 |

For a fixed number retained, the minimum and maximum follow from enumerating every subset for each pair and averaging the individual extremes. These are possible ranges under selective loss. They give no probability of reversal. Treating each reported value as rounded to the nearest tenth could move a difference by up to 0.10. The −0.058 margin would then be inconclusive.

**How few omissions can suffice?** Keep at least four regions in every eye. Allow the number kept to vary while maintaining equal animal weights. With the file values as given, the first possible positive mean occurs at 16 missing entries when each eye can lose different fields. Requiring the same regions within each pair raises this to 34 entries, or 17 region pairs. The [checker](check.py) maximizes the running total at each exact number of omissions after each animal. The best totals expressed as means at 15 and 16 unmatched omissions are −0.161 and +0.101. At 16 and 17 paired omissions they are −0.175 and +0.034.

**Bristol implication.** Record which fields are readable in both views for each eye, then test whether selective loss could change the sign of the result. Matching can help while leaving selection within an animal unresolved. A shared region name does not certify spatial alignment. Do not transfer these counts to a longitudinal study or select a field threshold from this example. [Q2](../../PLAN.md) remains open.

Run `python -B -S check.py eau_dataset.csv` with the [pinned original CSV](https://github.com/arvo2026-workshop/arvo2026-workshop/blob/fd3ef63fdbf4d03c7c47b500b3e5963db52d3f27/data/eau_dataset.csv). The checker normalizes line endings and verifies the SHA-256 before calculation. Source verified on 30 December 2026 UTC. The workshop files remain at the source.
