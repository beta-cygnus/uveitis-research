# Does the side pattern hold on different recording dates?

**It persists in the full held-out sample after excluding shared dates and litters. It does not reliably describe the latest recordings.** This check uses public mouse b-wave amplitudes from one facility, without ocular grades. It supplies a comparison of recorded amplitudes, not a uveitis result or a biological correction.

## Recording dates and selection

The [International Mouse Phenotyping Consortium](https://www.mousephenotype.org/) and The Jackson Laboratory provide JAX_ERG_003 measurements. The [parameter dictionary](https://www.ebi.ac.uk/mi/impc/solr/pipeline/select?q=procedure_stable_id%3AJAX_ERG_003+AND+parameter_stable_id%3A%28JAX_ERG_010_001+OR+JAX_ERG_012_001+OR+JAX_ERG_004_001+OR+JAX_ERG_007_001%29&rows=60&wt=json&fl=parameter_stable_id%2Cparameter_name%2Cunit_x%2Cprocedure_stable_id%2Cpipeline_stable_id%2Cparameter_id) distinguishes right and left. We required a unique record per specimen and parameter, identical session and specimen metadata, and positive amplitudes. Of 5,321 left-photopic records, excluding 726 original specimens left 4,595. The first two rows split the 406 scotopic dates in half, ending the first half on 3 February 2021.

| Scotopic subset | Right lower / total | Left lower | Ties | Dates | Right lower, dates weighted equally |
|---|---:|---:|---:|---:|---:|
| Earlier 203 dates | 1,391 / 2,294 | 901 | 2 | 203 | 61.6% |
| Later 203 dates | 1,005 / 1,754 | 746 | 3 | 203 | 55.9% |
| Experimental label | 2,128 / 3,565 | 1,433 | 4 | 387 | 59.2% |
| Control label | 268 / 483 | 214 | 1 | 189 | 53.8% |
| Neither date nor known litter shared with original 726, unknown litters excluded | 1,280 / 2,155 | 873 | 2 | 242 | 59.6% |
| 2025–26 only | 99 / 204 | 103 | 2 | 68 | 48.5% |

Rows overlap. Of 4,048 complete scotopic pairs, 2,396 had right lower, 1,647 left lower and five tied. Even assigning all 547 missing outcomes the other direction leaves 2,396/4,595 right lower. This statement applies to the fixed roster only.

**Calendar warning, identified after looking at the annual data.** Both conditions were complete in 3,709/3,709 eligible mice through 2023, 125/298 in 2024 and 201/588 in 2025–26. Litter codes also change from all numeric through 2023 to prefixed or unavailable later. A single metadata-group value cannot establish identical recording conditions. Among 67 recent dates contributing both types of records, the photopic right side was lower for 116/198 complete animals versus 170/347 missing the scotopic pair. Equal-date figures were 59.3% versus 53.2%. The sample contributing both is selective. Neither physiology nor an instrument change can be isolated.

## Comparing conditions within the same mouse

For the 4,035 complete mice, right was lower in 2,389 scotopic and 1,950 photopic records. Among strictly opposite signs, 830 had right lower only scotopically and 390 only photopically. Six further mice had a tie in either condition. Right lower by at least 20% occurred in 1,156 scotopic versus 851 photopic records, left lower by that amount in 608 versus 933.

Let Q be scotopic right/left divided by photopic right/left. Q below one indicates a smaller **relative** right amplitude under scotopic recording. This would cancel a constant multiplicative side factor shared across both conditions.

* Q was below one in 2,585/4,035 overall and 1,376/2,146 after the date and litter exclusions. Removing all six mice whose four recorded amplitudes repeated another tuple left 2,581/4,029. Matching values alone do not establish duplicate specimens.
* Q below one fell from 2,416/3,709 through 2023 to 82/201 in 2025–26. The recent result persisted in both labels (18/40 control and 64/161 experimental) and after exclusions (47/114). Perturbing each channel independently by up to 0.05 µV changed the recent count to between 81 and 83. This is an arithmetic stress only. Missing outcomes allow 82–469 of the 588 recent mice, so the recent full-roster direction is unknown.

## Six-mouse arithmetic check

Choose an eligible date uniformly, then six distinct mice uniformly on that date, then allocate exactly k right index eyes uniformly among the six. [Independent calculation](six.py) counts allocations with at least three index/fellow ratios ≤0.8. For each mouse it adds the three possibilities of skip, choose right, or choose left, tracking the chosen numbers and qualifying ratios. Divide each date's count by C(n,6) × C(6,k) and average. No random sampling is needed.

| Pool | Dates | Mice | Six right | Six left | Three each |
|---|---:|---:|---:|---:|---:|
| Scotopic | 257 | 3,630 | 26.15% | 6.08% | 12.05% |
| Photopic | 322 | 4,265 | 11.82% | 13.86% | 11.46% |
| Scotopic, common animals | 254 | 3,611 | 26.46% | 6.15% | 12.13% |
| Photopic, common animals | 254 | 3,611 | 13.73% | 15.95% | 13.12% |

These are scenario probabilities conditional on the recorded samples and allocation rule. The cutoff is illustrative. The numbers do not estimate the frequency of a biological effect or a false positive against a known null.

## Verification

Run `python -B side_check.py` for frozen aggregate arithmetic and `python -B six.py` for synthetic allocation checks. For full local replay add `--source DIR` to either command. Supply `matches.json` from the original matching step and the four corresponding IMPC responses `reserved-004.json`, `reserved-007.json`, `reserved-010.json`, `reserved-012.json` (right and left scotopic then right and left photopic). The optional replay tests this specific snapshot. The scripts do not fetch data, export identifiers or write results.
