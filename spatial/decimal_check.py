"""Independent 55-digit check of spatial tables and the reverse optical comparison."""
from argparse import ArgumentParser
from csv import DictReader
from decimal import Decimal as D, localcontext
from functools import lru_cache
import importlib.util
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOL = D("6e-12")  # Both source tables are rounded to 12 significant digits.
ONE = D(1)


def require(test, message):
    if not test:
        raise AssertionError(message)


def rows(root, file):
    with (root / "spatial" / file).open(newline="", encoding="ascii") as stream:
        yield from DictReader(stream)


@lru_cache(None)
def optical(q, s, n):
    """Evaluate two amplitudes at inputs x and q*x, without importing response.py."""
    if not s:
        return q**n
    x = (s / (1-s)) ** (ONE / n)

    def signal(u):
        power = u**n
        return power / (1 + power)

    return signal(q*x) / signal(x)


def compare(row, key, expected):
    if expected is None:
        require(row[key] == "", f"Expected infeasibility in {key}")
        return D(0)
    actual = D(row[key])
    scaled = abs(expected - actual) / max(ONE, abs(expected))
    require(scaled <= TOL, f"Mismatch in {key}: {actual} vs {expected}")
    return scaled


def common(root, optics):
    checked = set()
    finite, err = 0, D(0)
    for row in rows(root, "scenarios.csv"):
        case = tuple(D(row[k]) for k in ("w", "qhi", "s", "n", "e", "c", "loss"))
        w, q, s, n, e, c, loss = case
        require(case not in checked, "Duplicate common scenario")
        checked.add(case)

        # Direct corners over light, the rest of the retina and two recording factors.
        ratios = []
        for light, delta, before, after in product((ONE, q), (-c, c), (-e, e), (-e, e)):
            gain = optical(light, s, n)
            focal = gain * w * (1-loss)
            other = gain * (1-w) * (1+delta)
            ratios.append((focal+other) * (1+after) / (1+before))
        lo, hi = min(ratios), max(ratios)
        err = max(err, compare(row, "ratio_min", lo), compare(row, "ratio_max", hi))
        exact = (lo-D("1e-45") <= 1 <= hi+D("1e-45"))
        require(int(row["can_read_one"]) == int(exact), "Wrong equality flag")

        # At maximum gain, subtract the rest and solve for the *retained* local signal.
        for key, target in (("max_loss_at_one", ONE), ("min_loss_forced_drop_20", D(".8"))):
            retained = (target*(1-e)/(1+e)/optical(q,s,n) - (1-w)*(1+c)) / w
            boundary = 1-retained
            if target == 1:
                boundary = min(ONE, boundary)
            elif boundary > 1+D("1e-45"):
                boundary = None
            err = max(err, compare(row, key, boundary))

        # Reverse the no-error, stable-rest optical offset. With d=1-w*loss the
        # required optical gain is 1/d. Its later saturation is s/d, not s.
        d = 1-w*loss
        key = "q_offset_zero_error_stable_rest"
        if d <= s:
            compare(row, key, None)
            continue
        finite += 1
        decay, upper = optics.required_loss(float(d), float(s/d), float(n), 0)
        require(decay == upper and 0 <= decay < 1, "Unexpected reverse optical range")
        q_back = ONE / D(row[key])
        inverse_error = abs(1-q_back-D(str(decay)))
        require(inverse_error <= TOL, "Reverse optical check failed")
        err = max(err, inverse_error)
    require(len(checked) == 1665, "Wrong number of common scenarios")
    print(f"PASS {len(checked)} common cases, {finite} finite reverse optical checks, "
          f"max scaled discrepancy {err:.3g}")


def unequal(root):
    checked, err = set(), D(0)
    for row in rows(root, "heterogeneous.csv"):
        case = tuple(D(row[k]) for k in ("share", "q", "local_s", "other_s", "n"))
        w, q, s1, s2, n = case
        require(case not in checked, "Duplicate two-region scenario")
        checked.add(case)
        region = optical(q, s1, n)
        rest = optical(q, s2, n)
        high = w*region + (1-w)*rest
        actual, naive = (1-w)*rest, (1-w)*high
        for key, value in (("local_gain", region), ("other_gain", rest), ("overall_gain", high),
                           ("reweighted_share", w*region/high), ("full_loss_ratio", actual),
                           ("full_loss_naive", naive)):
            err = max(err, compare(row, key, value))
        # Interpolate between zero-loss and complete-loss ratios.
        for key, low in (("offset_if_possible", actual), ("offset_using_initial_share", naive)):
            expected = None if low > 1+D("1e-45") else 1-(1-low)/(high-low)
            err = max(err, compare(row, key, expected))
    require(len(checked) == 324, "Wrong number of unequal scenarios")
    print(f"PASS {len(checked)} two-region cases, max scaled discrepancy {err:.3g}")


def run(root):
    spec = importlib.util.spec_from_file_location("reference_optics", root / "optics" / "optics.py")
    optics = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(optics)
    with localcontext() as ctx:
        ctx.prec = 55
        common(root, optics)
        unequal(root)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="trusted project root")
    run(parser.parse_args().root.resolve())
