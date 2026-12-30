# Check trace acceptance, scan coverage and pooling

These fictional cases test the [offline review](../../../Review.html). Each uses one right eye per animal and one animal per unit. Each later value is compared with its own earlier value. Amplitudes and changes are in µV. The estimated peak P equals signed a plus b only when the same trough defines both measurements.

## Does the conclusion require an unverified trace?

Both eyes have scans at both dates, a = −20 throughout and an earlier b of 100. The accepted pair ends at b = 90. The pair with unverified acceptance ends at b = 130. Mean changes in both b and P are (+30 − 10)/2 = **+10** among reported pairs and **−10** among accepted pairs. Restricting to paired scans changes neither result. The blank structural grades exclude both from full criteria. Acceptance and joint eligibility answer different questions.

## Does a scan requirement reverse the specified endpoint?

Both trace pairs are accepted. Both start at a = −60, b = 110 and P = 50.

| Eye | Later a | Later b | Δ depth | Δ b | Δ P |
|---|---:|---:|---:|---:|---:|
| Lacks an earlier scan | −10 | 80 | −50 | −30 | +20 |
| Both scans | −60 | 120 | 0 | +10 | +10 |
| Equal-animal mean | | | −25 | −10 | +15 |

The scan requirement reverses mean b change from **−10 to +10**. Mean P change stays positive. A check limited to P misses the b-wave reversal.

As a control, change the omitted eye's later b from 80 to 105. Its b change becomes −5 and its P change +45. Mean b change now goes from +2.5 to +10 and mean P change from +27.5 to +10. The omitted b direction still differs, but there is no reversal between all and retained.

## Can pooling reverse both groups even with complete grading?

Ten eyes have separate inflammation and structure grades, matched scans and verified readability. Leave all ERG amplitudes blank. Count structural increases and subtract the rate with stable inflammation from the rate with falling inflammation.

| Group | Inflammation fell | Inflammation stable | Gap in percentage points |
|---|---:|---:|---:|
| A | 0/1 | 1/4 | −25 |
| B | 3/4 | 1/1 | −25 |
| Pooled | 3/5 | 2/5 | +20 |

The pooled gap is **+20** even though the gap is **−25** in each group. The eyes with falling inflammation come mostly from B, where structural increases are more common. No views are missing, so the visibility limits collapse to the reported gap in each analysis. Those limits cannot address group composition. The page should flag the reversal and withhold electrical and joint results.

With Playwright and Chromium available, run `node guard.cjs` from this directory. An optional file argument selects another copy of Review.html. Set `OCT_CHROME` to use a local browser executable. The check compares the rendered notices and tables with these hand calculations at widths of 1280, 768, 375 and 320 pixels. It does not establish why scans or traces are missing.
