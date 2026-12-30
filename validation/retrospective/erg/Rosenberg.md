# Does one gain account for a change in recording setup?

**The published same-day ratios strain a shared-gain explanation.** This is a conditional check on the equipment comparisons in [Rosenberg et al., *Eye* (2025)](https://doi.org/10.1038/s41433-025-03769-3). It uses the amplitude panels for dim dark b and 30 Hz flicker. The ratios come from the paper's comparison of recording setups, separate from the analysis of active versus inactive birdshot. They do not measure visibility or identify the reason for any change.

[The paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12130193/) reports same-day comparisons between systems in 17 control eyes from 10 people and between electrode types in 10 eyes from five people. It describes rejection of noisy recordings and artifact exclusion. We lack the roster by signal, the underlying amplitudes and accepted sweeps. Assume for each figure that both amplitude boxes cover the **same eyes with equal weights**, with standard medians, whiskers and all more extreme observations shown. No pairings are reconstructed. The supplementary caption file was unavailable in this check. The axes label log ratios, so we preserve those units without assuming a base.

| Comparison | Lower bound on residual per log ratio, one gain per eye | Also allowing a fixed conversion per response |
|---|---:|---:|
| [System, CEI custom / Diagnosys E3](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41433-025-03769-3/MediaObjects/41433_2025_3769_MOESM2_ESM.png) | 0.484 | 0.368 |
| [Electrodes, BA / DTL](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41433-025-03769-3/MediaObjects/41433_2025_3769_MOESM3_ESM.png) | 0.119 | 0.050 |

These are conservative lower bounds on the **largest** absolute residual anywhere in each panel. Values are rounded down after allowing ±4 pixels on each mark and both endpoint ticks. They are not typical errors, voltage thresholds or estimates of device bias.

## Why pairing uncertainty cannot remove the discrepancy

Let D and F be the two log ratios for each eye. If both are a common eye term plus a fixed term for the response and errors of at most E, every D−F must lie within 2E of a single constant. The same holds for the difference between corresponding sorted ranks. Componentwise inequalities persist after sorting. A median difference and a difference in minima or maxima therefore cannot be more than 4E apart. With no fixed terms, any one rank difference in absolute value is at most 2E.

At the original image size, the system median difference and minimum difference are +61 and −109.5 pixels in value direction. The electrode median and maximum differences are +4 and −33. In each case subtract 16 pixels from their separation and divide by four times the largest allowed vertical scale of (437 − 26 + 8)/4 pixels per log unit.

The system minimum relies on one extreme point. **A second check excludes that dependence.** If the 17-eye boxes have hinges at sorted ranks 5 and 13, at least 13 dark ratios are at or above their lower hinge and 13 flicker ratios at or below their upper hinge. At least nine eyes meet both conditions. Even after ±4 pixels the gap is at least (244 − 213 − 8) / 104.75, over **0.219 log units** in those eyes. This second check addresses a shared gain without fixed conversions.

Run `python -B -S rosenberg.py` for exact arithmetic. With Pillow, `python -B rosenberg.py --panels systems.png electrodes.png` verifies the two original image hashes and reads the native grid, box lines, whiskers and extreme markers. [The script](rosenberg.py) uses no participant records. For an archive request, prioritize response-specific calibration and the eye roster for each recording. If rosters differ or observations are omitted, these bounds need rechecking.
