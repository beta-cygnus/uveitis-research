"""Post hoc. Exact fixed-scale acceptance along an imposed change t to both Y peaks.

Call frontier(a,b,c,d,e) with X=(a,c), Y=(b,d), 100-fold X spacing,
q in [1/10,10], and fractional error e. The standalone function uses only
the standard library. The replay uses the shared profile solver for checks.
"""
from argparse import ArgumentParser
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import NamedTuple
import sys


class Frontier(NamedTuple):
    L: Q
    U: Q
    F: Q

    def fits(self, t):
        """Return forward and reverse feasibility, respectively. Their union allows either."""
        t = Q(str(t))
        if not 0 < t <= 1:
            raise ValueError("Use 0 < t <= 1")
        return self.F <= t, self.L <= t <= self.U


def frontier(a, b, c, d, e=Q(1, 10)):
    """Return endpoints or None if the unmodified nominal order is incompatible."""
    a, b, c, d, e = (Q(str(v)) for v in (a,b,c,d,e))
    if min(a,b,c,d) <= 0 or not 0 <= e < 1:
        raise ValueError("Expected positive amplitudes and 0 <= e < 1")
    k = (1-e)/(1+e)
    if any(k*x > y for x,y in combinations((a,b,c,d), 2)):
        return None
    return Frontier(k*a/d, min(Q(1), a/(k*b), c/(k*d)), k*max(a/b,a/d,c/d))


def require(test):
    if not test:
        raise ValueError("Frontier consistency check failed")


def verify(v, minimum):
    a,b,c,d = v
    e, qmin = Q(1,10), Q(1,10)
    r = frontier(*v,e)
    require((r is not None) == (minimum((1,100),(a,c),(b,d),10,10) <= e))
    if r is None:
        return None, 0
    L,U,F = r
    require(0 < L <= U <= 1 and L <= F <= 1)
    require((U < F) == (max(a/b,c/d)*81 > min(a/b,c/d)*121))
    edges = sorted({Q(0),L,U,F,Q(1)})
    points = set(edges[1:]) | {(x+y)/2 for x,y in zip(edges,edges[1:])} | {Q(3,4),Q(1,4)}
    for t in points:
        fwd,rev = r.fits(t)
        for low,high,fit in [(1,10,fwd),(qmin,1,rev),(qmin,10,fwd or rev),(1,1,fwd and rev)]:
            require(fit == (minimum((1,100),(a,c),(b*t,d*t),low,high) <= e))
    return r, len(points)


def summarize(panels, off, minimum):
    pairs, checks = [], 0
    for panel, group in panels.items():
        if panel == "Mdx52":
            continue
        for rank, mouse in enumerate(group,1):
            eligible = []
            for side, v in zip(("R","L"), mouse, strict=True):
                r,n = verify(v[off:off+4], minimum)
                checks += n
                if r is not None:
                    eligible.append(r)
                    if not off and (panel,rank,side) == ("DMDnull",6,"R"):
                        print("DMDnull rank 6 R lower split L,U,F", *(f"{float(x):.9f}" for x in r))
            pairs.append(eligible)
    rows = [r for p in pairs for r in p]
    complete = [p for p in pairs if len(p)==2]
    print(("lower","upper")[off], "eligible eyes",len(rows),"complete mice",len(complete),
          "incomplete",len(pairs)-len(complete),"t checks",checks)
    def reject(r,t):
        return not any(r.fits(t))
    tests = {
        "gap": lambda r: r.U < r.F,
        "reject at t=3/4": lambda r: reject(r,Q(3,4)),
        "reject at t=1/4": lambda r: reject(r,Q(1,4)),
        "reject at 3/4 then fit at 1/4": lambda r: reject(r,Q(3,4)) and not reject(r,Q(1,4)),
        "fit at 3/4 then reject at 1/4": lambda r: not reject(r,Q(3,4)) and reject(r,Q(1,4)),
        "nominal reject at 1/4": lambda r: r.F > Q(1,4),
    }
    for name,flag in tests.items():
        counts = [sum(map(flag,p)) for p in complete]
        single = sum(flag(r) for p in pairs if len(p)==1 for r in p)
        total = sum(map(flag,rows))
        require(total == sum(counts) + single)
        print(name, total, "mice 0/1/2", *(counts.count(i) for i in range(3)), "single hit",single)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--mouse-dir", type=Path, default=Path(__file__).resolve().parent)
    base = parser.parse_args().mouse_dir.resolve()
    sys.path[:0] = [str(base),str(base.parent)]
    import source
    from profile_bounds import minimum
    text = (base/"profiles.csv").read_text(encoding="ascii")
    require(sha256(text.encode("ascii")).hexdigest() == source.LOCK)
    panels = source.parse(text, dict(DMDnull=12,Mdx=16,Mdx2cv=16,Mdx52=6,Mdx5cv=16))
    tie = frontier(81,121,121,121)
    require(tie.U == tie.F == Q(9,11) and all(tie.fits(tie.U)))
    require(frontier(1,2,1,2,0) is None)
    for offset in (0,1):
        summarize(panels, offset, minimum)
    print("PASS exact boundaries, tied inputs and every intervening region")


if __name__ == "__main__":
    main()
