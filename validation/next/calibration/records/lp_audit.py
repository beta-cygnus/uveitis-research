"""Optional offline verification via HiGHS with exact rational certificates.

No projected inequalities or ratio-graph tests enter the LP. The simplex basis
or dual support only proposes a certificate. Its proof uses exact fractions.
All measurements and grouping in this check are offline.
"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random
import sys

try:
    import highspy as hs
except ImportError as exc:
    raise SystemExit("Optional check needs highspy and numpy in this Python environment.") from exc


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def exact(eqns, n):
    """Recover and verify the unique solution of a sparse equation system."""
    pivots = {}
    for coeff, rhs in eqns:
        c = {j:F(v) for j, v in coeff.items() if v}
        rhs = F(rhs)
        while c:
            j = min(c)
            factor = c.pop(j)
            if j not in pivots:
                pivots[j] = ({k:v/factor for k, v in c.items()}, rhs/factor)
                break
            other, value = pivots[j]
            rhs -= value*factor
            for k, v in other.items():
                c[k] = c.get(k, 0)-factor*v
                if not c[k]: del c[k]
        else:
            check(not rhs, "inconsistent certificate support")
    check(len(pivots) == n, "underdetermined certificate support")
    x = [F(0)]*n
    for j in reversed(range(n)):
        c, rhs = pivots[j]
        x[j] = rhs - sum(a*x[k] for k, a in c.items())
    return x


def rows(base, later, U, pct):
    """Return inequalities Mx<=b with z=min(1, q_v) to maximize."""
    # X_i for both baseline magnitudes, q_v and h_vi, then z.
    # All variables are free. Their bounds are explicit inequalities.
    n, m, e = len(base), len(later), F(pct)/100
    z = 2*n+m+n*m
    M = [({z:1}, 1), ({z:-1}, 0)]
    for i, pair in enumerate(base):
        for w, y in enumerate(pair):
            M.extend([({2*i+w:1}, F(y)/(1-e)), ({2*i+w:-1}, -F(y)/(1+e))])
    for k, visit in enumerate(later):
        q = 2*n+k  # inverse gain
        M.append(({z:1, q:-1}, 0))
        for i, pair in enumerate(visit):
            h = 2*n+m+n*k+i  # signed offset times inverse gain
            if U is not None:
                for d in (-1, 1): M.append(({h:d, q:-F(U)}, 0))
            for w, y in enumerate(pair):
                X = 2*i+w
                M.extend([({X:1, h:1, q:-F(y)/(1-e)}, 0),
                          ({X:-1, h:-1, q:F(y)/(1+e)}, 0)])
    return [({j:F(a) for j, a in c.items() if a}, F(b)) for c, b in M], z


def dual(M, z, ray, impossible):
    # Farkas contradiction 0<=-1, or an upper bound z<=0 when only zero
    # inverse gain is possible. Normalize the support and check every term.
    # Tolerances only propose supports. Acceptance always requires exact equality.
    for tol in (1e-12, 0, 1e-9, 1e-7):
        S = [M[i] for i, a in enumerate(ray) if abs(a)>tol]
        target = [0]*z+[int(not impossible), -int(impossible)]
        system = [({i:c[j] for i,(c, _) in enumerate(S) if j in c}, target[j])
                  for j in range(z+1)]
        system.append(({i:b for i,(_, b) in enumerate(S) if b}, target[-1]))
        try:
            mult = exact(system, len(S))
            if min(mult)>=0 and all(sum(mult[i]*v for i, v in c.items())==b
                                    for c, b in system): return
        except ArithmeticError:
            continue
    raise ArithmeticError("No exact rejection certificate")


def lp(base, later, U, pct):
    M, z = rows(base, later, U, pct)
    p = hs.Highs()
    for name, value in (("output_flag", False), ("threads", 1), ("presolve", "off"),
                         ("solver", "simplex"), ("primal_feasibility_tolerance", 1e-10),
                         ("dual_feasibility_tolerance", 1e-10)):
        check(p.setOptionValue(name, value)==hs.HighsStatus.kOk, name)
    inf = hs.kHighsInf
    p.addVars(z+1, [-inf]*(z+1), [inf]*(z+1))
    for c, b in M:
        p.addRow(-inf, float(b), len(c), list(c), [float(v) for v in c.values()])
    p.changeColCost(z, -1)
    p.run()
    status = p.getModelStatus()
    if status==hs.HighsModelStatus.kInfeasible:
        _, have, r = p.getDualRay()
        check(have, "no ray")
        dual(M, z, r, True)
        return "infeasible"
    check(status==hs.HighsModelStatus.kOptimal, str(status))
    basis = p.getBasis()
    nonbasic = lambda v: v!=hs.HighsBasisStatus.kBasic
    # A nonbasic row has zero slack. A nonbasic free variable is zero.
    equalities = [row for row, s in zip(M, basis.row_status) if nonbasic(s)]
    equalities += [({j:1}, 0) for j, s in enumerate(basis.col_status) if nonbasic(s)]
    x = exact(equalities, z+1)
    check(all(sum(x[j]*v for j, v in c.items())<=b for c, b in M), "basis infeasible")
    if not x[z]:
        dual(M, z, p.getSolution().row_dual, False)
        return "zero_only"
    # Independently undo the substitution and check original amplitudes.
    n, m, e = len(base), len(later), F(pct)/100
    for k, visit in enumerate([base,*later]):
        q = x[2*n+k-1] if k else F(1)
        check(q>0, "nonpositive inverse gain")
        for i, pair in enumerate(visit):
            u = x[2*n+m+n*(k-1)+i]/q if k else F(0)
            check(U is None or abs(u)<=U, "shift too large")
            for w, y in enumerate(pair):
                pred = x[2*i+w]/q+u
                check(pred>0 and abs(y-pred)<=e*pred, "outside box")
    return "positive"


def csv_rows(p):
    with p.open(encoding="utf-8-sig", newline="") as fh: return list(csv.DictReader(fh))


def cases(records):
    # Match the printed-reference analysis. No duplicated or simulated visits here.
    path = records.parent.parent / "pig" / "printed.csv"
    P = defaultdict(dict)
    for r in csv_rows(path):
        i = int(r["step"])
        if r["eye"]=="OD" and r["adapt"]=="DA" and 3<=i<=6 and r["animal"]!="B422":
            k = r["animal"], r["visit"]
            check(i not in P[k], "duplicate")
            P[k][i] = F(r["a_uv"]), F(r["b_uv"])
    check(len(P)==22 and all(len(v)==4 for v in P.values()), "11 paired eyes")
    seen = set()
    for r in csv_rows(records.parent / "observed" / "results.csv"):
        if r["reference"]!="printed": continue
        eye, e = r["animal"], F(r["pct"])
        check((eye, e) not in seen, "duplicate reference")
        seen.add((eye, e))
        visits = [[P[eye, key][i] for i in range(3, 7)] for key in ("base", "later")]
        valid = bool(int(r["feasible"]))
        cap = F(r["min_u_uv"]) if valid else None
        for U in (F(0), F(20), None):
            yield "printed", eye, visits, U, e, valid and (U is None or cap<=U)
        if valid and cap:
            yield "boundary", eye, visits, cap, e, True
            yield "boundary", eye, visits, max(0, cap-F(1, 1000)), e, False
    check(seen == {(eye, e) for eye, _ in P for e in (0, 5, 10, 20)},
          "incomplete historical tests")
    for f in ("fictional_joint.csv", "fictional.csv"):
        ds = defaultdict(lambda:defaultdict(dict))
        for r in csv_rows(records / f):
            check(r["accepted"]=="yes", "fixture quality")
            k = r["animal"], r["eye"]
            steps = ds[k][int(r["visit"])]
            i = int(r["step"])
            check(i not in steps, "duplicate fixture step")
            steps[i] = F(r["a_uv"]), F(r["b_uv"])
        for k, dated in ds.items():
            check(set(dated) == {0, 1, 2} and all(set(v) == {1, 2} for v in dated.values()),
                  "incomplete fixture")
            visits = [[row[i] for i in sorted(row)] for _, row in sorted(dated.items())]
            for e in (0, 5, 10, 20):
                for U in (0, 7, 20, None): yield "fiction", k, visits, U, e, None
    # Cyclic profiles and exact boundary cases from the free-shift checks.
    for multiple in (2, 16):
        V = [[(F(x), F(multiple*x)) for x in row]
             for row in ((64, 81, 72),(72, 64, 81),(81, 72, 64))]
        for i, j in combinations(range(3), 2):
            for U in (0, None): yield "cycle", (multiple, i, j),[V[i], V[j]], U, 10, True
        yield "cycle", multiple, V, 0, 10, False
        yield "cycle", multiple, V, None, 10, multiple==2
        if multiple==2:
            yield "cycle", multiple, V, F("3.787974"), 10, False
            yield "cycle", multiple, V, F("3.787975"), 10, True
    for n,(V, e, b) in enumerate((
        ([[(5, 5)],[(5, 6)]], 0, False),
        ([[(5, 5)],[(5, 5)]], 0, True),
        ([[(5, 5)],[(5, 6)],[(10, 10)]], 0, False),
        ([[(100, 102)], [(100, 140)], [(140, 100)]], 10, False),
        ([[(9, 11)], [(11, 9)], [(4, 4)]], 10, True),
        ([[(9, 11)], [(11, 9)], [(4, 4)]], F("9.999999"), False),
        ([[(5, 2)]*16,[(7, 1)]*16,[(7, 1)]*16], 0, True),
        ([[(5, 2),(5, 5)],[(7, 1),(5, 6)]], 0, False),
    )):
        yield "sign", n, V, None, e, b
        yield "sign", n, V, 10, e, None
    # Four groups in rotation: known feasible, noisy, extra offsets and random.
    rng = Random(730803)
    for m in (1, 2, 3):
        for j in range(100):
            n = rng.randint(1, 4)
            e = F(rng.choice([0, 5, 10, 20, 50, F(17, 3), F(1, 4)]))
            U = rng.choice([F(0), F(1, 3), F(2), F(21, 4), F(36)])
            base = [(F(rng.randint(10, 130), rng.randint(1, 4)),
                     F(rng.randint(10, 130), rng.randint(1, 4))) for _ in range(n)]
            if j%7==0: base[0] = (base[0][0], base[0][0])
            V = [base]
            for k in range(m):
                g = F(rng.randint(2, 12), rng.randint(3, 8))
                later = []
                for pair in base:
                    u = max(U*F(rng.randint(-8, 8), 8), -g*min(pair)/2)
                    if j%4==0:
                        z = tuple((g*y+u)*(1+e*rng.randint(-1, 1)/100) for y in pair)
                    elif j%4==1:
                        z = tuple((g*y+u)*F(rng.randint(9, 11), 10) for y in pair)
                    elif j%4==2:
                        z = tuple(g*y+abs(u)+F(11, 4) for y in pair)
                    else:
                        z = tuple(F(rng.randint(1, 150), rng.randint(1, 5)) for y in pair)
                    later.append(z)
                V.append(later)
            for limit in (U, None):
                yield "random", j, V, limit, e, True if j%4==0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path, default=Path(__file__).resolve().parent,
                        help="Folder containing joint.py, free.py and the fictional CSVs")
    records = parser.parse_args().records.resolve()
    sys.path.insert(0, str(records))
    from joint import feasible
    from free import free_fit
    counts = defaultdict(Counter)
    profiles = defaultdict(Counter)
    for label, case, visits, U, e, expected in cases(records):
        base,*later = [[tuple(map(F, p)) for p in row] for row in visits]
        e = F(e)
        if U is not None: U = F(U)
        name = "free" if U is None else "bounded"
        key = (label, case, len(later), U, e)
        try:
            cert = lp(base, later, U, e)
            answer = cert=="positive"
            test = free_fit(base, later, e) if U is None else feasible(base, later, U, e)
            check(answer is test and (expected is None or answer==expected),
                  f"LP {cert}, exact algorithm {test}, expected {expected}")
        except Exception as ex:
            raise ArithmeticError(f"Failure {key}") from ex
        counts[(label, len(later), name)][cert] += 1
        if label=="printed":
            profiles[e][U] += int(answer)
    print("test / later visits / shift / verified yes / excluded / only zero min q / total")
    total = Counter()
    for key, c in sorted(counts.items()):
        total.update(c)
        print(*key, c["positive"], c["infeasible"], c["zero_only"], sum(c.values()))
    print("printed compatible among 11 eyes, percent | U=0 / U=20 / free")
    expected_counts = {0:(0, 0, 0), 5:(0, 3, 5), 10:(6, 9, 10), 20:(9, 9, 10)}
    for e, c in sorted(profiles.items()):
        check((c[0], c[20], c[None]) == expected_counts[e], "unexpected eye counts")
        print(e, c[0], c[20], c[None])
    check(total==Counter(positive=510, infeasible=312, zero_only=12), "unexpected case totals")
    zero = {k:v["zero_only"] for k, v in counts.items() if v["zero_only"]}
    check(zero=={("random", 2, "free"):5, ("random", 3, "free"):2, ("sign", 1, "free"):1,
                 ("sign", 2, "free"):2, ("fiction", 2, "free"):2}, "unexpected zero cases")
    print(f"All {sum(total.values())} comparisons match, {dict(total)}")

if __name__=="__main__": main()
