"""Ward Figure 4.4. Public aggregate checks and constructed examples only."""
from collections import Counter
from fractions import Fraction as F
from math import sqrt

# PDF p. 150, /Meta389 form coordinates. Y tick centres 0 and 1.
ZERO, ONE = F("46.926"), F("94.926")
MARKS = [(F("115.45"), F("9.72")), (F("166.93"), F("13.92"))]
OBS = [((y-ZERO)/(ONE-ZERO), h/(ONE-ZERO)) for y,h in MARKS]
TOL = F(1, 100)  # sensitivity in plotted units, not statistical uncertainty


def verify():
    (m0,e0),(m1,e1) = OBS
    for day,(m,e) in zip((35,67),OBS):
        print(day, "mean", round(float(m),6), "SEM", float(e))
    gap = m1-m0-2*TOL
    # Variance bound for retaining at least 95% of each visit, n <= 78.
    span2 = (e0+e1+2*TOL)**2 * F(77,19)
    assert gap > 0 and gap**2 > span2
    print("Conditional lower mean difference at >=95% overlap:",float(gap)-sqrt(span2))
    print("Full overlap minimum fraction increasing, score caps 5 and 4:",
          float(gap/5), float(gap/4))
    # Equal weighting of 12 eye scores, each an average of four integer grades.
    step = min(abs(m0-F(j,48)) for j in range(241))
    assert F(5,1000) < step < TOL
    print("Day 35 minimum discrepancy at 12 full four-grade eyes:", float(step))

    # Invented histograms of four-component totals. The six in common
    # can keep exactly the same sum. None of the remaining eight sums match.
    common = Counter({3:2,4:1,5:1,8:1,13:1})
    before = Counter({4:4,5:2,7:1,11:1})
    after = Counter({13:8})
    assert not (before & after)
    assert common.total()==6 and before.total()==after.total()==8
    for hist,(m,e) in zip([common+before,common+after],OBS):
        n = hist.total()
        total = sum(hist.elements())
        sq = sum(x*x for x in hist.elements())
        mean = F(total,4*n)
        sem = sqrt(F(n*sq-total**2,16*n*n*(n-1)))
        assert n == 14 and abs(mean-m)<F(1,1000) and abs(sem-e)<0.001
        # Either structural grade is possible at every constructed total.
        # Any remaining sum in 0..12 splits into three integers in 0..4.
        assert all(0 <= x-s <= 12 for x in hist for s in (1,2))
        print("Constructed n, sum, sum of squares, mean, SEM:", n,total,sq,float(mean),sem)
    # On six ties all start at S=1. Of eight non-ties six start at 2.
    # Raise j ties and lower j of the six non-tied 2s. Preserve S margins.
    for j in range(common.total()+1):
        final = Counter({1:6-j+2+j, 2:j+6-j})
        assert final == Counter({1:8,2:6})
    print("Compatible rises among the six constructed ties: 0 through 6")


if __name__ == "__main__":
    verify()
