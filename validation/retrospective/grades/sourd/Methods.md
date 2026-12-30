# Source and calculation checks

[Back to the findings](README.md) · [Exploratory plan](Plan.md)

**Attribution.** The numerical transcription and panel inventory adapt Figures 2 and S1–S4 from Sourd et al., [Single-cell and spatial transcriptomic analyses of gene therapy-associated retinal inflammation in non-human primates](https://doi.org/10.1016/j.omta.2026.201726), © 2026 The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We changed the presentation, calculated derived contrasts and added a sensitivity analysis. The original authors did not perform or endorse this reanalysis. No source images are redistributed.

## Audit trail

Run from this directory with Python 3.10 or newer. The normal run uses the standard library with no network or writes.

```sh
python sourd.py
```

[sourd.py](sourd.py) verifies the [transcription](records.csv), recalculates every output and stops on a mismatch. `--write` replaces only [changes.csv](changes.csv), [gains.json](gains.json) and [coverage.csv](coverage.csv) with their recalculated contents. An [independent check](Check.md) also tests choices of actual numbered repeats.

Optional source verification uses local copies of the original [mmc1.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/mmc1.pdf), [PMC13148909.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/PMC13148909.1.xml) and [gr2.jpg](https://pmc-oa-opendata.s3.amazonaws.com/PMC13148909.1/gr2.jpg) in a separate directory. Preserve these filenames. The code pins raw SHA-256 digests and checks eye, dates, lesion and media statements plus 12 ERG summary numbers repeated in the article. Those numbers come from the same study. This is a transcription check only.

```sh
python sourd.py --source /path/to/originals
python sourd.py --source /path/to/originals --pixels
```

The second command also uses pypdf and Pillow. It verifies the dates in the captions and checks each manually mapped OCT position in the embedded rasters. In this PDF, sampling 345 central pixels per position gives 0–1 dark pixels for the three blank slots and 236–324 for the 81 displayed strips. The code flags values outside the expected bands of fewer than 10 or more than 200. This check detects panel placement in the specified file only. It never assigns a quality grade, detects lesions or registers anatomy. In `coverage.csv`, 1 means shown and 0 means missing from the printed row.

## From printed rows to changes

- PDF pages refer to the file, counting its cover as page 1. S3 on page 7 is animal 1 and S4 on page 9 is animal 2. Read across as baseline R, baseline L, week 10 R, week 10 L. Captions follow on pages 8 and 10. Use only the visits with published numbers even though the text also discusses other visits.
- The 48 eye × response × visit blocks contain 98 numbered recordings and 48 summaries. A separate reading checked the 436 printed numeric fields. The NHP1 left DA0.01 blocks have **three** numbered rows on both dates despite the caption's duplicate description. Other blocks have two. All 144 summary fields are compatible with arithmetic means after allowing for rounding of each input and summary. No mean is silently overwritten.
- `a_uv` preserves the signed negative amplitude. `response_uv` is b for DA0.01, DA3, DA10 and LA3, the oscillatory potential sum for OP and the flicker amplitude for LA30. The latter is the nominal label, with 28.3 Hz displayed in the header. The `_ms` columns preserve the corresponding printed time entries, including the OP sum time. No unprinted a-wave entries are filled. A = −a and P = b + a only when both amplitudes are given. The [ISCEV standard](https://pmc.ncbi.nlm.nih.gov/articles/PMC9192408/) motivates this conditional convention. It cannot confirm the device's marker choices here.
- Changes and percentages use the displayed summaries, with week 10 minus baseline and baseline as the percentage denominator. Sign checks use numbered recordings only. Each reported scalar is allowed half its last printed unit in either direction, including ties. For each numbered P add both component radii and keep its original within-row pairing. Take the smallest lower and largest upper limits per date. Call those [a,b] at baseline and [c,d] at week 10, using lowercase letters here as interval ends. The difference range is [c−b,d−a]. Only a strict sign yields a direction. Rounding ranges are conditional on nearest-value display. They cannot capture unreported measurement errors.

## Sensitivity to shared gain

For positive response intervals a multiplier h > 0 applied to week 10 admits equality if and only if **a/d ≤ h ≤ b/c**. Intersect these constraints over signals within an eye. In `gains.json`, lower exceeding upper records a failed intersection. A nonempty intersection under the continuous relaxation alone does not guarantee an actual repeat choice or compatibility with both raw waves.

After seeing the contrasts we calculated the smallest extra allowance E in measured µV on **P per date per signal**. This permits independent signed discrepancies up to E before scaling, even when they differ by date or signal. It is separate from any error already allowed in the printed values. Conditions become a − E ≤ h(d + E) and h(c − E) ≤ b + E for every signal. With t = h/(1+h) the minimum is

```text
min over t in [0,1] of max over signals of
    max(0, a(1−t) − dt, ct − b(1−t)).
```

An upper envelope of straight lines attains a minimum at an endpoint or a line intersection. Enumerating them with rational arithmetic gives `extra_uv`. For these data the value lies below every starting lower bound and every follow-up lower bound. The code also checks that the expanded intervals intersect at a finite positive multiplier. No maximum gain, optical model, animal-level inference, significance threshold or instrument tolerance was fitted.
