"""Check signed-peak subdivisions and conditional lower bounds on h movement."""
from fractions import Fraction as F
from statistics import mean

import curve
import edge
import nested
import refine


def denominator(data, controls, panel, second=False):
    """Upper bound for the sum of the two group means of |s A12 - 20|."""
    starts = [a for (name, _), (a, _) in controls.items() if name == panel]
    m = data[0]
    coords = data[1] if second else m
    top, bottom = (F(m[12, "a", "A"][k]) for k in ("top_y", "bottom_y"))
    result = sum(sorted(starts)[-10:])/5
    for bar, sign in (("A", 1), ("B", -1)):
        y = sorted(F(coords[12, "a", bar]["y"+str(i)]) for i in range(1, 11))
        if not top+8 < y[0] <= y[-1] < bottom-8:
            raise ArithmeticError("Need interior chart coordinates")
        low = min(starts) + 50 - 200*(mean(y[-2:])-top+8)/(bottom-top)
        result += 50 - 200*(mean(y)-top-8)/(bottom-top)
        # |A-s*20| = A-s*20 + 2 max(0,s*20-A). The signed constants cancel.
        result += 2*max(0, sign*20-low)
    return result


def screen(data, controls, second, loss, slopes=edge.SLOPES):
    # Evaluate both residuals at h8. Allow X to rise by loss microvolts.
    ch = {k:(x-loss, y) for k, (x, y) in edge.charts(data, second).items()}
    masks, _ = edge.surviving(ch, controls, slopes)
    possible = nested.test(ch, controls, False)
    cases = {q: a for q in edge.unpack(masks) if (a := possible(q))}
    chart = curve.chart(data, second)
    def reduced(x, y):
        a, p = chart(x, y)
        return a-loss, p
    left = {q for q, anchors in cases.items()
            if any(refine.check_case(reduced, controls, q, a, False)[0] for a in anchors)}
    return (sum(v.bit_count() for v in masks), len(cases), len(left)), left


def check(data, controls, both):
    high = denominator(data, controls, "Mdx")
    high2 = denominator(data, controls, "Mdx", True)
    print("Mdx movement denominators:", float(high), float(high2))
    if not (0 < high < 700 and 0 < high2 < 700):
        raise ArithmeticError("Movement denominator")
    for label, src, second, amount, slopes, expected in (
        ("reading 1", data, False, "0", edge.SLOPES, (315, 282, 95)),
        ("reading 2", data, True, "0", edge.SLOPES, (14, 10, 0)),
        ("reading 2", data, True, "0.07", edge.SLOPES, (23, 17, 0)),
        ("both", both, False, "0.28", (145, 123, 130), (48, 34, 0)),
    ):
        counts, left = screen(src, controls, second, F(amount), slopes)
        print(f"Signed Mdx {label}, residual allowance {amount} uV:", counts)
        if counts != expected or (label == "reading 1" and edge.SIGNED not in left):
            raise ArithmeticError("Signed subdivision mismatch")
