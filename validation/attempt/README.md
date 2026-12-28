# Would another registration method recover missed pairs?

**No extra success is guaranteed after AWVGD+CD.** Every other method’s successes could lie inside its 31 successes, even simultaneously. Reversing the order can help on these same images. Among 27 failures of CD alone, at least 15 succeeded with AWVGD+CD. Assume fixed outcomes on the same 43 selected pairs. The 52 pairs initially screened out remain unknown.

[Tian’s Bristol thesis, pp. 53–55](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=70) defines success as expert acceptance of registration. [Table 3.1, p. 56](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=73) reports the rates below. Each has a unique count under nearest rounding over 43 pairs. The [author manuscript, §3, pp. 5–7](https://arxiv.org/pdf/2203.00069#page=5) also states 31 successes directly.

| Method | Rate | Accepted | Added on 12 combined failures | Combined added on this method’s failures |
|---|---:|---:|---:|---:|
| AWVGD+CD (combined) | 72.09% | 31 | — | — |
| CD | 37.21% | 16 | 0–12 | 15–27 |
| VOTUS+Z | 23.26% | 10 | 0–10 | 21–31 |
| Harris-PIIFD+Z | 18.60% | 8 | 0–8 | 23–31 |
| SRWCR, 3D-SGR, GDB-ICP+Z, GFEMR+Z, each | 0% | 0 | 0 | 31 |

If the first method accepts a pairs and the second accepts b, retrying any k of the 43 − a failures adds between **max(0, b + k − 43)** and **min(b, k)**. Up to 43 − k second successes fit outside that subset. All compatible placements are possible given the margins alone. With one retry overall, no particular failed pair is guaranteed to recover. With CD first, any 13 failures contain at least one combined success, whereas 12 can contain none.

## Reading the ten cases carefully

1. [Thesis p. 57](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=74) and manuscript p. 6 describe ten cases with 100% improvement.
2. The authors associate that improvement with CD failure among combined successes.
3. This implies at least ten combined-only successes.
4. The converse would require every CD failure rescued by combined to have that improvement label.
5. Reading ten as the entire difference would require 21 shared successes, exceeding CD’s 16.
6. Retain the one-way reading. It puts no tighter limit on the overlap than the table.

## A cost illustration

Suppose each attempt takes its Table 3.1 mean, with serial runs, no reuse, immediate acceptance decisions and no review cost. Testing all pairs with combined alone costs 43 × 1,131 = **48,633 modeled seconds**. For the same two-method coverage, combined then CD costs 48,633 + 12 × 1,120 = 62,073 versus 43 × 1,120 + 27 × 1,131 = 78,697 in reverse. For two fixed methods with all failures retried, try the higher accepted-count per second first to minimize this sum. Harris-PIIFD+Z is the exception to starting with combined in this table, at 48,959 versus 51,249 seconds for those two orders. Even that adds cost over combined alone for zero guaranteed gain. Actual times on failures, shared processing, reader effort and future performance are unknown.

## Limits and checks

* The manuscript’s 38% for CD cannot be a nearest whole-percent count on 43. Use the finer thesis table. [Table 3.3](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=80) implies 16, 15, 14, 16, 16 and 16 for the six graph weights. Each could add 0–12 after combined. AWVGD alone failed throughout. [Table 3.2](https://research-information.bris.ac.uk/ws/portalfiles/portal/441134116/Final_Copy_2024_10_01_Tian_X_PhD.pdf#page=77) reports 16.27% for patch descriptors. Seven of 43 gives 16.28% under nearest rounding or 16.27% by truncation. Seven is unconfirmed.
* No cross-tab of successes by difficulty was verified. Figure 3.8 varies cube size. Given eligible set sizes 13, 7, 12 and 11 and 31 total combined successes, separate limits are 1–13, 0–7, 0–12 and 0–11. At least eight successes were in Sets 1–2 together. This cannot establish per-eye lesion visibility.

Run `python -B verify.py` for exact count conversion and enumeration of admissible overlaps from the transcribed rates. Thesis tables were checked through indexed Bristol pages and the manuscript directly. The most useful additional record would be pair-by-method acceptance alongside field-specific visibility.
