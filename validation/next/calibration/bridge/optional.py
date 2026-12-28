"""Optional independent check of unchanged input, slope limit one.

Use lp_audit.py for sparse exact equations and dual certificates only.
No joint solver, knot-elimination code or fitted values enter this LP.
"""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

CAPS = {"fixed": F(1), "ten": F("1.10"), "fifteen": F("1.15"), "free": None}
ERRORS = (0, 5, 10, 20)
LIMITS = (0, 5, 10, 20, 50, 100)
LIGHT = (F("0.1"), F("0.3"), F(1), F(3))
# Columns 0..7 are baseline A,B at four strengths. The remaining variables
# are inverse gain r, four shifts h_i=r*u_i and the minimum margin z.
R, H, Z = 8, 9, 13


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def data(path):
    values = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            animal = row["animal"]
            if row["eye"] != "OD" or row["adapt"] != "DA" or animal == "B422":
                continue
            step = int(row["step"])
            if 3 <= step <= 6:
                key = row["visit"], step
                eye = values.setdefault(animal, {})
                require(key not in eye, "Duplicate measurement")
                eye[key] = F(row["a_uv"]), F(row["b_uv"])
    require(len(values) == 11, "Expected eleven paired right eyes")
    return {eye: [[v[day, i] for i in range(3, 7)] for day in ("base", "later")]
            for eye, v in values.items()}


def inequalities(visits, pct, gain, peak, D):
    e, G = F(pct, 100), CAPS[gain]
    for visit in visits:
        a, b = visit[0]
        # Then r=(B0-A0)/(B1-A1) is positive and bounded even without G.
        require(b/(1+e) > a/(1-e), "Positive separation argument does not apply")
    M = [({R: -1}, 0)]
    if G is not None:
        M.extend([({R: 1}, G), ({R: -1}, -1/G)])
    for i, (base, later) in enumerate(zip(*visits)):
        for sign in (-1, 1):
            M.append(({Z: 1, R: -D, H+i: sign}, 0))
        for wave, (x, y) in enumerate(zip(base, later)):
            j = 2*i + wave
            M.extend([({j: 1}, x/(1-e)), ({j: -1}, -x/(1+e)),
                      ({j: 1, H+i: 1, R: -y/(1-e)}, 0),
                      ({j: -1, H+i: -1, R: y/(1+e)}, 0)])
            if i and peak is not None:
                smaller, larger = (j, j-2) if wave and i > peak else (j-2, j)
                M.extend([({smaller: 1, larger: -1}, 0),
                          ({larger: 1, smaller: -LIGHT[i]/LIGHT[i-1]}, 0)])
    return [({j: F(c) for j, c in row.items() if c}, F(b)) for row, b in M]


def simplex(M, cert):
    # Numerical HiGHS only proposes which equalities enter a certificate.
    hs = cert.hs
    p = hs.Highs()
    for option, value in (("output_flag", False), ("threads", 1), ("presolve", "off"),
                          ("solver", "simplex"), ("primal_feasibility_tolerance", 1e-10),
                          ("dual_feasibility_tolerance", 1e-10)):
        require(p.setOptionValue(option, value) == hs.HighsStatus.kOk, option)
    inf = hs.kHighsInf
    p.addVars(Z+1, [-inf]*(Z+1), [inf]*(Z+1))
    for c, b in M:
        p.addRow(-inf, float(b), len(c), list(c), [float(a) for a in c.values()])
    p.changeColCost(Z, -1)
    p.run()
    status = p.getModelStatus()
    if status == hs.HighsModelStatus.kInfeasible:
        _, available, ray = p.getDualRay()
        require(available, "Missing rejection ray")
        cert.dual(M, Z, ray, True)
        return None
    require(status == hs.HighsModelStatus.kOptimal, str(status))
    basis = p.getBasis()
    basic = hs.HighsBasisStatus.kBasic
    eq = [row for row, stat in zip(M, basis.row_status) if stat != basic]
    eq.extend(({j: 1}, 0) for j, stat in enumerate(basis.col_status) if stat != basic)
    x = cert.exact(eq, Z+1)
    require(x[R] > 0 and all(sum(x[j]*a for j, a in c.items()) <= b for c, b in M),
            "No verified primal witness")
    if x[Z] == 0:
        cert.dual(M, Z, p.getSolution().row_dual, False)
    return x


def minimum(visits, pct, gain, peak, cert):
    D = F(0)
    for iteration in range(32):
        x = simplex(inequalities(visits, pct, gain, peak, D), cert)
        if x is None:
            require(not iteration, "Unexpected failure after feasible point")
            return None
        bound = max(abs(u) for u in x[H:Z])/x[R]
        require(x[Z] == (D-bound)*x[R], "Margin mismatch")
        if bound == D:
            # Exact primal at D and dual z<=0. Recover the original amplitudes.
            for i, (base, later) in enumerate(zip(*visits)):
                u = x[H+i]/x[R]
                for j, (a, b) in enumerate(zip(base, later)):
                    initial = x[2*i+j]
                    final = initial/x[R] + u
                    for obs, fit in ((a, initial), (b, final)):
                        require(fit > 0 and 100*abs(obs-fit) <= pct*fit, "Measurement box")
            return D
        require(not iteration or bound < D, "No certified improvement")
        D = bound
    raise ArithmeticError("No conclusion after 32 iterations")


def evaluate(archive, cert):
    minima = {}
    for eye, e, gain in product(sorted(archive), ERRORS, CAPS):
        candidates = [minimum(archive[eye], e, gain, p, cert) for p in range(4)]
        d = min((c for c in candidates if c is not None), default=None)
        # Rerun without any between-strength order or slope constraints.
        require(d == minimum(archive[eye], e, gain, None, cert), "Relaxation changed minimum")
        minima[eye, e, gain] = d
    require(len(minima) == 176, "Missing profile settings")
    print("All 176 minima agree after removing shape constraints, including",
          sum(d is None for d in minima.values()), "infeasible")
    thresholds = [minima["B416", 10, key] for key in CAPS]
    require(thresholds == [None, F(84151, 9900), 0, 0], "Unexpected B416 thresholds")
    return minima


def compare(table, minima):
    expected = {(*k, U): int(d is not None and d <= U)
                for k, d in minima.items() for U in LIMITS}
    seen = set()
    with table.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            k = (row["animal"], int(row["pct"]), row["gain"], int(row["U"]))
            require(k not in seen and k in expected, "Unexpected or duplicate row")
            seen.add(k)
            require(str(expected[k]) == row["feasible"], f"Disagreement {k}, LP {expected[k]}")
    require(seen == set(expected) and len(seen) == 1056, "Missing cases")
    print("PASS all 1,056 unchanged-input decisions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibration", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--table", type=Path, help="Optional path to unchanged.csv")
    args = parser.parse_args()
    calibration = args.calibration.resolve()
    sys.path.insert(0, str(calibration / "records"))
    import lp_audit
    archive = data(calibration.parent / "pig" / "printed.csv")
    minima = evaluate(archive, lp_audit)
    print("Percent, gain, compatible out of 11 at U =", *LIMITS)
    for e, gain in product(ERRORS, CAPS):
        a = [minima[k, e, gain] for k in archive]
        print(e, gain, *(sum(d is not None and d <= U for d in a) for U in LIMITS))
    print("B416, 10%, exact minimum shift bound (uV)")
    for gain in CAPS:
        d = minima["B416", 10, gain]
        print(gain, d, float(d) if d is not None else "infeasible at any finite bound")
    compare(args.table or calibration / "bridge" / "unchanged.csv", minima)


if __name__ == "__main__":
    main()
