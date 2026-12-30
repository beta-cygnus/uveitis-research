# How much can one stored peak move?

**The choice of trial set can matter even with a fixed peak time.** In one [Lindner example exam](https://doi.org/10.1007/s10633-025-10017-2), choosing the highest sample within 0.5 ms of the stored peak changed the signed peak by at most 1.56 µV on four averaged traces. With the time held fixed, the smallest radius covering every leave-one-trial-out alternative was 3.33–8.67 µV. Check the accepted trial list before attributing differences to peak placement.

The [week-8 calculation](../Peak.md) puts a conditional boundary near 3.15145 µV **per date** at G = 1.10 and four pixels. It concerns the signed peak P = b − a, or peak voltage minus the pre-flash reference. This is D in the [marker analysis](../../markers/README.md). We measure the same voltage difference here. The source supplies one exam and one pair of marks per channel. It cannot measure accuracy against a true peak or calibrate a different study.

## Change the mark on the same average

Use all recorded trials and the first 100 pre-flash samples for the reference. Keep the trough fixed. Each change below is relative to the stored b marker, in µV. The last column chooses the highest voltage among the stored sample and its two neighbors.

| Dark-adapted label and eye | Trials | Stored P | 0.5 ms earlier | 0.5 ms later | Local maximum |
|---|---:|---:|---:|---:|---:|
| 1 R | 4 | 343.13 | +1.54 | −14.91 | +1.54 |
| 1 L | 4 | 293.73 | +1.55 | −13.64 | +1.55 |
| 3 R | 3 | 342.22 | −2.44 | −10.49 | 0.00 |
| 3 L | 3 | 331.61 | +0.05 | −12.63 | +0.05 |

The later displacement is deliberate. It always lands on a lower sample. A single sample of timing uncertainty has different effects in the two directions. These values describe signed peak movement directly.

## Change the trials

Omit each trial in turn and recompute the mean trace and its reference. For any set of estimates the smallest symmetric radius around one unknown value is half their range, attained at the midpoint. This compares a per-date allowance with alternative readings without declaring one correct.

| Dark-adapted label and eye | Radius at stored time, µV | Radius after choosing the local maximum in each average, µV |
|---|---:|---:|
| 1 R | 3.334 | 2.251 |
| 1 L | 8.669 | 6.645 |
| 3 R | 4.521 | 4.531 |
| 3 L | 8.229 | 9.517 |

These overlapping omissions are hypothetical. They include trial variation and reference changes. If an archive fixes the accepted sweeps, discard alternatives that conflict with that record. The exercise supplies no evidence of coordinated errors across arms or dates in Shayan.

## Replay

Run `python -B -S compare.py` here. In [choices.csv](choices.csv) omission 0 retains all trials. Other numbers identify the single omitted source column. Add `--source PATH_TO_ZIP` for [Lindner supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12137496.1/10633_2025_10017_MOESM1_ESM.zip). [The replay](compare.py) uses the existing [hash-checked reader](../../markers/markers.py), verifies the archived one-sample differences and recomputes all 14 omissions. Source credit to Moritz Lindner, [article licence CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). ERGtools2 declares GPL v3 or later. Only derived summaries are included.
