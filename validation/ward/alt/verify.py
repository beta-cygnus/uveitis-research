"""Constructed arithmetic example for Ward Figure 4.4, using grades 1..4."""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def verify():
    # Each tuple gives initial total, later total, original structural score.
    # These are invented feasibility witnesses, never assigned to source eyes.
    ties = [(5,5,1)] * 4
    exchange = [(5,t,2) for t in (12,13,13,13)]
    fixed = [(4,t,1) for t in (5,7,12)] + [(6,15,3)]*2 + [(16,15,4)]
    examples = ties + exchange + fixed
    n = len(examples)
    assert n == 14 and sum(x==y for x,y,_ in examples)==4
    attainable = {(sum(ds), ds[-1]) for ds in product(range(1,5),repeat=4)}
    hist = Counter({1:7,2:4,3:2,4:1})
    assert Counter(s for x,y,s in examples) == hist
    for j in range(5):
        later = [2]*j + [1]*(4-j) + [1]*j + [2]*(4-j) + [s for x,y,s in fixed]
        assert Counter(later) == hist
        changes = Counter()
        for (x,y,s),z in zip(examples,later,strict=True):
            assert (x,s) in attainable and (y,z) in attainable
            changes[x==y, z-s] += 1
        assert changes[True,1] == changes[False,-1] == j
        assert changes[True,0] == 4-j and changes[False,0] == 10-j
    tol = F(1,1000)
    for index, day, t, q, marker, bar in [
        (0,35,80,576,"115.45","9.72"), (1,67,140,1644,"166.93","13.92")
    ]:
        totals = [r[index] for r in examples]
        assert sum(totals)==t and sum(x*x for x in totals)==q
        mean = F(t,4*n)
        sem2 = F(n*q-t*t,16*n*n*(n-1))
        read = (F(marker)-F("46.926"))/48
        err = F(bar)/48
        assert abs(mean-read)<tol
        assert (err-tol)**2 < sem2 < (err+tol)**2
        print(day, "invented mean",float(mean), "SEM",float(sem2)**0.5)
    print("All grades 1..4. Four fixed ties permit 0..4 structural rises.")


if __name__ == "__main__":
    verify()
