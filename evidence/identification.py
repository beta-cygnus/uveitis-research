"""Exact checks for the ordered-strength ambiguity. No fitting or file writes."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from runpy import run_path


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def paired(m, t, c, z):
    return m*z/(1+z), c*m*t*z/(1+t*z)


def pure(m, t, c, x):
    """Unique pure-optics candidate for the line through two distinct baseline values."""
    if t == 1:
        return (m, t) if c == 1 else None
    m0 = m*(1-c*t)/(1-t)
    return (m0, c*t) if m0 > max(x) else None


def holdout(x1, x2, x3, y1, y3):
    """Return a conditional positive prediction at an interior baseline value."""
    if not (0 < x1 < x2 < x3 and 0 < y1 < y3):
        raise ValueError("Require ordered positive endpoint data and an interior baseline.")
    fraction = (1/x2-1/x1)/(1/x3-1/x1)
    return 1/((1-fraction)/y1 + fraction/y3)


def verify_curve(m, t, c, z):
    x, y = zip(*(paired(m, t, c, v) for v in z))
    require(all(1/a == c*t/b + (1-t)/m for a, b in zip(x, y)), "Reciprocal line")
    for a, b in zip(x[1:-1], y[1:-1]):
        require(holdout(x[0], a, x[-1], y[0], y[-1]) == b, "Interior prediction")
    candidate = pure(m, t, c, x)
    if candidate is not None:
        m0, t0 = candidate
        z0 = [v/(m0-v) for v in x]
        require(all(0 < a < b for a, b in zip(z0, z0[1:])), "Input order")
        require(all(paired(m0, t0, F(1), v) == (a,b)
                    for v,a,b in zip(z0,x,y)), "Pure alternative")
    return candidate, x, y


def check_model():
    n = predictions = 0
    z = [F(1,10000), F(1,4), F(1), F(100), F(150)]
    for m,t,c in product(map(F, (1,50,180)),
                         (F(1,500),F(1,4),F(3,4),F(19,20),F(999,1000)),
                         (F(1,50),F(3,10),F(3,4),F(1))):
        candidate, x, y = verify_curve(m, t, c, z)
        require(candidate is not None and candidate[0] >= m, "Attenuation alternative")
        n += len(x)
        predictions += len(x)-2
    require((n, predictions) == (300,180), "Coverage")
    print(f"PASS {n} exact attenuation comparisons across 60 synthetic profiles, "
          f"{predictions} interior predictions.")
    m, c = F(100), F(3,4)
    z = [F(1,3), F(1), F(3)]
    candidate, x, y = verify_curve(m, F(1,2), c, z)
    require((candidate,x,y) == ((125,F(3,8)),(25,50,75),(F(75,7),25,45)), "Example")
    for high in (40,50,75):
        z_gain = [F(a,100-a) for a in (10,20,high)]
        candidate, x, y = verify_curve(m, F(2), c, z_gain)
        require((candidate is not None) == (high < 50) == all(b>a for a,b in zip(x,y)),
                "Gain boundary")
    candidate, x, y = verify_curve(m, F(1), c, z)
    require(candidate is None, "Unit light with constant loss")
    require(pure(m,F(1),F(1),x) == (m,1), "Identity")
    for a,b in zip(x,y):
        m0 = F(10**9)
        _, approx = paired(m0,c,F(1),a/(m0-a))
        require(0 < approx/b-1 < F(1,10**7), "Weak-input limit")
    print("PASS example, gain boundary, identity and weak-input limit.")


def check_reference(root):
    profiles = run_path(str(root/"optics"/"optics.py"))["PAIRS"]
    groups = {"interior":[], "tie":[], "below":[], "above":[]}
    for key,(x,_) in profiles.items():
        a,b,c = x
        if a < b < c:
            groups["interior"].append(key)
        elif b in (a,c):
            groups["tie"].append(key)
        elif b < min(a,c):
            groups["below"].append(key)
        elif b > max(a,c):
            groups["above"].append(key)
        else:
            raise AssertionError("Unclassified reference profile")
    require(groups == {"interior":[], "tie":["I"], "below":["V"],
                       "above":["II","III","IV","VI","VII"]}, "Reference order")
    print("PASS 0/7 reference profiles in strict rising order. "
          "Middle tied in I, below both in V, above both in II, III, IV, VI, VII.")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--base", type=Path, default=Path(__file__).resolve().parents[1],
                   help="Root containing optics/ (default: parent of evidence/)")
    args = p.parse_args()
    check_model()
    check_reference(args.base)
