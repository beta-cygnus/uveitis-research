"""Check selected ratios from the two B416 interval proofs by direct LP.

Keep separate earlier and later knots. Ties force equality. Use g times the
latent magnitudes as variables, so every fixed-ratio model is linear.
"""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys

from optional import data, require

LIGHT = tuple(map(F, ("0.1", "0.3", "1", "3")))
G, U = F("1.10"), F(84151, 9900)
LO, HI = F("0.90"), F("1.10")
# Columns 0..15 for scaled magnitudes, 16 for gain, 17..20 for offsets.
GAIN, OFFSET, N = 16, 17, 21


def program(visits, q, peak):
    knots = sorted((x*factor, v, i) for v, factor in enumerate((F(1), q))
                   for i, x in enumerate(LIGHT))
    M = [({GAIN: 1}, G), ({GAIN: -1}, -1/G)]
    for i in range(4):
        M.extend([({OFFSET+i: 1}, U), ({OFFSET+i: -1}, U)])
    for k, (light, v, i) in enumerate(knots):
        for wave, y in enumerate(visits[v][i]):
            j = 2*k + wave
            if v == 0:
                M.extend([({j: 1, GAIN: -y/LO}, 0), ({j: -1, GAIN: y/HI}, 0)])
            else:
                M.extend([({j: 1, OFFSET+i: 1}, y/LO), ({j: -1, OFFSET+i: -1}, -y/HI)])
            if k:
                low, high = (j, j-2) if wave and k > peak else (j-2, j)
                ratio = light/knots[k-1][0]
                M.extend([({low: 1, high: -1}, 0), ({high: 1, low: -ratio}, 0)])
    return M, knots


def check_peak(visits, q, peak, cert):
    M, knots = program(visits, q, peak)
    hs = cert.hs
    p = hs.Highs()
    for key, value in (("output_flag", False), ("threads", 1), ("presolve", "off"),
                       ("solver", "simplex"), ("primal_feasibility_tolerance", 1e-10)):
        require(p.setOptionValue(key, value) == hs.HighsStatus.kOk, key)
    p.addVars(N, [-hs.kHighsInf]*N, [hs.kHighsInf]*N)
    for row, rhs in M:
        p.addRow(-hs.kHighsInf, float(rhs), len(row), list(row), list(map(float, row.values())))
    p.run()
    status = p.getModelStatus()
    if status == hs.HighsModelStatus.kInfeasible:
        _, available, ray = p.getDualRay()
        require(available, "Missing infeasibility ray")
        cert.dual(M, N-1, ray, True)  # nonnegative combination giving 0 <= -1
        return False
    require(status == hs.HighsModelStatus.kOptimal, str(status))
    basis = p.getBasis()
    basic = hs.HighsBasisStatus.kBasic
    equations = [r for r, s in zip(M, basis.row_status) if s != basic]
    equations.extend(({j: 1}, 0) for j, s in enumerate(basis.col_status) if s != basic)
    x = cert.exact(equations, N)
    require(all(sum(x[j]*a for j, a in row.items()) <= rhs for row, rhs in M),
            "No exact feasible point recovered")
    for k, (_, v, i) in enumerate(knots):
        for wave, obs in enumerate(visits[v][i]):
            magnitude = x[2*k+wave]/x[GAIN]
            fit = x[GAIN]*magnitude + x[OFFSET+i] if v else magnitude
            require(fit > 0 and 10*abs(obs-fit) <= fit, "Unscaled amplitude check failed")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibration", type=Path, default=Path(__file__).resolve().parent.parent)
    root = parser.parse_args().calibration.resolve()
    sys.path.insert(0, str(root / "records"))
    import lp_audit
    visits = data(root.parent / "pig" / "printed.csv")["B416"]
    # Also exercise the exact equality at the proposed dimmer endpoint.
    dim = ((visits[1][1][1]/HI - U)/G) / (3*visits[0][0][1]/LO)
    require(dim == F(2517839, 6496611), "Unexpected lower endpoint")
    selected = ["0.38756", str(dim), "0.38757", "0.5", "0.75", "1", "1.5", "2", "2.6142", "2.6143"]
    for i, text in enumerate(selected):
        fits = [check_peak(visits, F(text), j, lp_audit) for j in range(8)]
        require(any(fits) == (0 < i < len(selected)-1), f"Unexpected result at {text}")
        print(text, "feasible" if any(fits) else "excluded")
    print("PASS 10 ratios x 8 possible peak positions for B416 OD at K=1")


if __name__ == "__main__":
    main()
