"""One common baseline per eye and strength across up to three later visits."""
import json
from fractions import Fraction as Q
from itertools import product
from math import gcd, lcm
from pathlib import Path
from local import MAX_BYTES, MAX_STEPS, Parser, decimal, fit, parse, require

MAX_VISITS = 3
MAX_PIVOTS = 256
LABELS = {
    "joint_fit": "One baseline fits all visits",
    "separate_only": "Only separate fits succeed",
    "separate_failure": "At least one visit fails separately",
}


def verify(ok):
    if not ok:
        raise RuntimeError("Internal certificate failed. No conclusion.")


def solve(rows, n):
    """Find nonnegative q with b+c.q >= 0 in every row, or prove impossible.

    Basic slacks equal row constants plus coefficients times nonbasic
    variables. Zero objective, dual simplex, smallest-index ties (Bland).
    """
    variables = [tuple(int(i == j) for j in range(n+1)) for i in range(1, n+1)] + rows
    basic, free = list(range(n, n+len(rows))), list(range(n))
    # Store den[i]*basic[i] = row[0] + sum(row[j+1]*free[j]).
    # Dividing only by a positive gcd keeps every pivot exact and small.
    tab = [list(row) for row in rows]
    den = [1]*len(rows)
    for _ in range(MAX_PIVOTS):
        r = min((i for i, row in enumerate(tab) if row[0] < 0),
                key=basic.__getitem__, default=None)
        if r is None:
            q = [Q(0)] * n
            for var, row, scale in zip(basic, tab, den):
                if var < n:
                    q[var] = Q(row[0], scale)
            verify(all(a[0]+sum(c*x for c, x in zip(a[1:], q)) >= 0 for a in variables))
            return q
        row = tab[r]
        j = min((k for k in range(n) if row[k+1] > 0), key=free.__getitem__, default=None)
        if j is None:
            # den[r]*basic[r] - sum(row[k+1]*free[k]) is a nonnegative
            # combination of original slacks. Verify it is constant < 0.
            cert = [den[r]*variables[basic[r]][k] - sum(c*variables[v][k]
                    for c, v in zip(row[1:], free)) for k in range(n+1)]
            verify(cert == [row[0]] + [0]*n and cert[0] < 0 and max(row[1:]) <= 0)
            return None
        pivot = row[j+1]
        out = [-a for a in row]
        out[j+1] = den[r]
        for i, other in enumerate(tab):
            scale = other[j+1]
            if i != r and scale:
                other[j+1] = 0
                changed = [pivot*a+scale*b for a, b in zip(other, out)]
                divisor = gcd(den[i]*pivot, *changed)
                den[i] = (den[i]*pivot)//divisor
                tab[i] = [v//divisor for v in changed]
        tab[r], den[r] = out, pivot
        basic[r], free[j] = free[j], basic[r]
    raise RuntimeError("Pivot limit reached. No conclusion.")


def project(visits, U):
    """Eliminate the shared A,B for each strength via interval intersection."""
    constraints = set()
    # Upper bounds on A,-A,B,-B,A-B,B-A respectively, times q_v.
    # For every listed set of forms summing to zero the selected
    # upper limits must sum to at least zero, even across visits.
    cycles = ((0, 1), (2, 3), (4, 5), (0, 3, 5), (1, 2, 4))
    n = len(visits)
    choices = [(cycle, tuple(product(range(n), repeat=len(cycle)))) for cycle in cycles]
    for strength in zip(*visits):
        bounds = []
        for v, (a, b, c, d) in enumerate(strength):
            offset = U if v else 0
            bounds.append((b+offset, offset-a, d+offset, offset-c, b-c, d-a))
        unit = lcm(*(x.denominator for row in bounds for x in row))
        scaled = [[int(v*unit) for v in row] for row in bounds]
        for cycle, selections in choices:
            for dates in selections:
                coeff = [0]*n
                for date, form in zip(dates, cycle):
                    coeff[date] += scaled[date][form]
                if min(coeff) < 0:
                    divisor = gcd(*coeff)
                    constraints.add(tuple(x//divisor for x in coeff))
    return sorted(constraints)


def reconstruct(visits, U, q):
    """Confirm one baseline per strength and a shift for each later measurement."""
    verify(len(q)+1 == len(visits) and min(q) > 0)
    for initial, *rest in zip(*visits):
        al, ah, bl, bh = initial
        dl, dh = al-bh, ah-bl
        for z, (a, b, c, d) in zip(q, rest):
            al, ah = max(al, z*(a-U)), min(ah, z*(b+U))
            bl, bh = max(bl, z*(c-U)), min(bh, z*(d+U))
            dl, dh = max(dl, z*(a-d)), min(dh, z*(b-c))
        A = max(al, bl+dl)
        B = max(bl, A-dh)
        verify(0 < al <= A <= ah and 0 < bl <= B <= bh and dl <= A-B <= dh)
        for z, (a, b, c, d) in zip(q, rest):
            g = 1/z
            u = max(-U, a-g*A, c-g*B)
            verify(abs(u) <= U and a <= g*A+u <= b and c <= g*B+u <= d)


def feasible(base, later, U, pct):
    """Validated rational (a,b) profiles in the same strength order."""
    require(1 <= len(later) <= MAX_VISITS and 1 <= len(base) <= MAX_STEPS
            and all(len(v) == len(base) for v in later), "Invalid profile sizes.")
    require(0 <= pct <= 50 and U >= 0, "Invalid limits.")
    e, U = Q(pct)/100, Q(U)
    visits = []
    for visit in (base, *later):
        boxes = []
        for a, b in visit:
            require(min(a, b) > 0, "Positive amplitudes required.")
            boxes.append((Q(a)/(1+e), Q(a)/(1-e), Q(b)/(1+e), Q(b)/(1-e)))
        visits.append(boxes)
    q = solve(project(visits, U), len(later))
    if q is None:
        return False
    reconstruct(visits, U, q)
    return True


def counts(keys):
    return dict(eyes=len(keys), animals=len({a for a, _ in keys}))


def audit(text, offset_uv, error_pct):
    U, pct = decimal(offset_uv), decimal(error_pct)
    require(pct <= 50, "Error allowance must be between 0 and 50 percent.")
    records, dates, steps, fictional = parse(text)
    require(len(dates) <= MAX_VISITS, "At most three later visits. No dates discarded.")
    groups = {name: [] for name in LABELS}
    for key, series in records.items():
        base, *later = [[series[v, s] for s in steps] for v in ("0", *dates)]
        separate = [fit([(*x, *y) for x, y in zip(base, visit)], pct) for visit in later]
        ok = all(f is not None and f.minimum_uv <= U for f in separate)
        joint = feasible(base, later, U, pct)
        verify(not joint or ok)
        if pct == 0 or len(later) == 1:
            verify(joint == ok)
        label = "joint_fit" if joint else ("separate_only" if ok else "separate_failure")
        groups[label].append(key)
    return dict(fictional=fictional, offset_uv=str(U), error_pct=str(pct),
                steps=len(steps), later_visits=len(dates), total=counts(records),
                by_result={k: counts(v) for k, v in groups.items()})


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("file", type=Path, help="Local coded CSV in the local.py format")
    parser.add_argument("--offset-uv", required=True, help="Absolute shift limit in microvolts")
    parser.add_argument("--error-pct", required=True, help="0 for exact values, up to 50 percent")
    parser.add_argument("--json", action="store_true", help="Print aggregate JSON")
    args = parser.parse_args()
    try:
        with args.file.open("rb") as f:
            text = f.read(MAX_BYTES+1).decode("ascii")
        r = audit(text, args.offset_uv, args.error_pct)
    except (UnicodeError, OSError):
        parser.exit(2, "Could not read local ASCII CSV.\n")
    except (RuntimeError, ValueError) as exc:
        parser.exit(2, f"Stopped. {exc}\n")
    if args.json:
        print(json.dumps(r, indent=2))
        return
    print("FICTIONAL EXAMPLE" if r["fictional"] else "LOCAL BASELINE CHECK")
    print(f"Matched strengths: {r['steps']}  Later visits: {r['later_visits']}")
    print(f"Offset bound: {r['offset_uv']} uV   Relative allowance per value: {r['error_pct']}%")
    if r["error_pct"] == "0":
        print("Exact reported values assumed, without rounding tolerance.")
    for k, counts_ in [("Total", r["total"]), *r["by_result"].items()]:
        print(f"{LABELS.get(k,k):38} {counts_['eyes']:4} eyes   {counts_['animals']:4} animals")
    print("Animal counts can overlap. Compatibility cannot identify a cause.")


if __name__ == "__main__":
    main()
