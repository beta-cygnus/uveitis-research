# Could a wrong fellow-eye link change the answer?

**Yes.** Suppose an archived study could justify a 2 µV peak allowance per date and one recording gain per animal. The first fictional roster permits equal corrected peak changes. The second rules them out. Only two right-eye assignments differ. All eight measurement histories and every group mean stay the same.

Use the [paired-eye format](Eyes.md) and set G = 1.10. These invented amplitudes in µV illustrate a check on linkage. Never change a real roster to find a fit.

## Roster 1

```csv
group,animal,eye,a0,b0,a1,b1
R,A1,L,100,160,100,160
R,A1,R,400,460,400,460
R,A2,L,100,160,100,160
R,A2,R,400,460,400,460
V,B1,L,100,160,100,520
V,B1,R,400,460,400,520
V,B2,L,100,160,100,280
V,B2,R,400,460,400,40
```

## Roster 2

```csv
group,animal,eye,a0,b0,a1,b1
R,A1,L,100,160,100,160
R,A1,R,400,460,400,460
R,A2,L,100,160,100,160
R,A2,R,400,460,400,460
V,B1,L,100,160,100,520
V,B1,R,400,460,400,40
V,B2,L,100,160,100,280
V,B2,R,400,460,400,520
```

## Expected minimum peak allowance per date

| Who shares a gain | Roster 1, µV | Roster 2, µV |
|---|---:|---:|
| All eyes | 7.143 | 7.143 |
| Each group | 3.946 | 3.946 |
| Each animal | **1.761** | **3.946** |
| Each eye separately | 0 | 0 |

Both groups start at mean (a, b) = (250, 310). R stays there. V ends at (250, 340). The signed peak P = b − a changes by 30 µV more in V. One V eye ends at P = −360 because b = 40 and a = 400. Both amplitudes are positive. Check the voltage reference before using a below-baseline peak.

At follow-up the two V animals have mean peaks 270 and −90 in roster 1, versus 30 and 150 in roster 2. Those animal means determine what a shared gain can change. In the first roster, the calculator’s per-animal example also uses 250/43 µV (about 5.81 µV) of trough allowance per date to reconcile both waves. That is one sufficient choice. A peak allowance alone does not decide agreement in both waves.

## Exact check

Give each eye weight w = +¼ in V and −¼ in R. Each permitted reciprocal gain h lies in [10/11, 11/10]. At each visit a peak error affects b alone. Write C = Σw(hP₁ − P₀) and W = Σ|w|(1 + h). Opposite errors between arms and dates can cancel a contrast of magnitude E × W. Thus `E* = min |C|/W`.

For a common h, C = 30h and W = 2 + 2h, giving 50/7 at the lower endpoint. For group gains take R high and V low to get 580/147. For animal gains keep R high. In V use low for 270 and high for −90 to get 530/301, or low for both 30 and 150 to recover 580/147. These positive minima can be verified by minimizing `C − E*W`. Each indicated endpoint minimizes its own linear term and the sum is zero.

With separate eye gains, set h = 11/10 for R and the negative V peak, and 11/12 for the three positive V peaks. Each corrected group then averages 66 µV at follow-up. No peak adjustment is needed. All displayed fits preserve positive a and b. Nothing in this construction establishes a recording error, an actual gain ceiling or a biological effect.
