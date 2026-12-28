"""Exact fictional stress test of shared visibility, missing traces and ERG.

Run with no arguments to check the two committed sensitivity tables. Use
--write to regenerate. Each setting is a thought experiment. There is no
calibration to a laboratory or a species and no observed animal in this file.
"""
from collections import Counter
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import product
from pathlib import Path
import sys

from profile_bounds import prepare, witness

HERE = Path(__file__).resolve().parent
S = (F(1, 10), F(1), F(10))
GAINS = (F(3, 4), F(1))
SHIFTS = (F(1), F(5, 4), F(3, 2), F(2))
HALF, QUARTER, THREE = F(1, 2), F(1, 4), F(3, 4)
FIVE = F(1, 20)


def response(z):
    return 462*z/(1+z)


def signals(q, g):
    return tuple(response(s) for s in S), tuple(g*response(q*s) for s in S)


def reader_pair(p, rho):
    return (1-rho)*p*p + rho*p


def share(first, second):
    return second/(first+second) if first+second else None


def screen(hidden=HALF, rho=HALF, pass_real=THREE, pass_hidden=QUARTER,
           accept_loss=HALF, accept_other=THREE, loss_real=THREE, loss_hidden=QUARTER):
    """Expected fractions per recorded candidate, before any functional test."""
    p = (1-hidden, hidden)
    both = (reader_pair(THREE, rho), reader_pair(HALF, rho))
    field = (pass_real, pass_hidden)
    gain_loss = (loss_real, loss_hidden)
    readers = [n*b for n, b in zip(p, both)]
    clear = [r*f for r, f in zip(readers, field)]
    yes = [c*l*accept_loss for c, l in zip(clear, gain_loss)]
    no = [c*(1-l)*accept_other for c, l in zip(clear, gain_loss)]
    # No conditional-independence assumption between field pass and unanimity.
    low = [n*max(0, b+f-1) for n, b, f in zip(p, both, field)]
    high = [n*min(b, f) for n, b, f in zip(p, both, field)]
    return dict(reader_selected=sum(readers), reader_hidden_share=share(*readers),
                selected=sum(clear), hidden_share=share(*clear),
                free_min_hidden_share=share(high[0], low[1]),
                free_max_hidden_share=share(low[0], high[1]),
                same_n_min_hidden_share=max(low[1], sum(clear)-high[0])/sum(clear),
                same_n_max_hidden_share=min(high[1], sum(clear)-low[0])/sum(clear),
                pre_quality_loss_share=sum(c*l for c, l in zip(clear, gain_loss))/sum(clear),
                tested=sum(yes+no), tested_loss=sum(yes), tested_hidden_loss=yes[1],
                tested_loss_share=sum(yes)/sum(yes+no), missed_real_loss=p[0]*gain_loss[0]-yes[0])


def selection_grid():
    for p, r, k, f, (u, v), (loss_r, loss_h) in product(
            (QUARTER, HALF, THREE), (F(0), HALF, F(1)), (HALF, THREE, F(1)),
            (F(0), QUARTER, HALF, THREE), ((HALF, THREE), (THREE, HALF), (F(1), F(1))),
            ((THREE, QUARTER), (HALF, HALF), (QUARTER, THREE))):
        out = screen(p, r, k, f, u, v, loss_r, loss_h)
        assert 0 <= out['free_min_hidden_share'] <= out['hidden_share'] <= out['free_max_hidden_share'] <= 1
        assert out['free_min_hidden_share'] <= out['same_n_min_hidden_share'] <= out['hidden_share']
        assert out['hidden_share'] <= out['same_n_max_hidden_share'] <= out['free_max_hidden_share']
        assert 0 <= out['tested_hidden_loss'] <= out['tested_loss'] <= out['tested'] <= out['selected'] <= 1
        yield dict(hidden=p, shared=r, real_pass=k, hidden_pass=f,
                   loss_accepted=u, other_accepted=v, real_loss=loss_r, hidden_loss=loss_h, **out)


def two_directions():
    """Same three pairs, two opposite scales, no rounding or measurement error."""
    x, y = signals(F(2), THREE)
    assert x == (42, 231, 420) and y == (F(231, 4), 231, 330)
    m = prepare(S, x, y, HALF, 2)
    assert m.intervals(0) == [(F(11, 20), F(11, 14)), (F(11, 8), F(10, 7))]
    assert m.requirement(1)[0] == F(3, 25)
    for q, g in ((F(2), THREE), (HALF, F(7, 5))):
        knots = witness(S, x, y, q, g, 0)
        # Log-log linear interpolation gives a positive continuous curve,
        # nondecreasing with log slope <= 1 in each interval.
        assert all(b <= d and a*d <= b*c
                   for (a, b), (c, d) in zip(knots, knots[1:]))
    print('PASS same peaks, g=3/4 and g=7/5 both feasible under opposite shifts')


def states():
    """A second calculation by enumerating equally weighted fictional slots.

    The reader and pass dice are independent given the latent class.
    """
    for h, g, shared, a, b, f, t in product(range(2), range(4), range(2),
                                            range(4), range(4), range(4), range(4)):
        loss = g < (1 if h else 3)
        first, second = a < 3-h, (a if shared else b) < 3-h
        passed = f < (1 if h else 3)
        accepted = t < (2 if loss else 3)
        yield bool(h), loss, first, second, passed, accepted


def totals():
    c = Counter()
    for hidden, loss, a, b, field, accepted in states():
        c["base"] += 1
        c["true_both"] += int(loss and not hidden)
        c["qualified"] += int(accepted)
        c["field"] += int(field)
        if a and b:
            c["readers"] += 1
            c["reader_hidden"] += int(hidden)
            if field:
                c["selected"] += 1
                c["selected_loss"] += int(loss)
                c["selected_hidden"] += int(hidden)
                if accepted:
                    c["tested"] += 1
                    c["tested_loss"] += int(loss)
                    c["tested_hidden_loss"] += int(hidden and loss)
    out = screen()
    assert c['base'] == 4096 and c['true_both'] == 1536
    assert c["readers"] == 4096*out['reader_selected'] == 2112
    assert c["reader_hidden"] == c['readers']*out['reader_hidden_share'] == 768
    assert c["selected"] == 4096*out['selected'] == 1200
    assert c["selected_hidden"] == c['selected']*out['hidden_share'] == 192
    assert c["selected_loss"] == c['selected']*out['pre_quality_loss_share'] == 804
    for k in ('tested', 'tested_loss', 'tested_hidden_loss'):
        assert c[k] == out[k]*4096
    assert c['tested'] == 699 and c['tested_loss'] == 402 and c['tested_hidden_loss'] == 24
    assert out['free_min_hidden_share'] == 0 and out['free_max_hidden_share'] == F(8, 21)
    assert out['same_n_min_hidden_share'] == 0 and out['same_n_max_hidden_share'] == F(368, 1200)
    assert out['missed_real_loss']*4096 == c['true_both']-c['tested_loss']+c['tested_hidden_loss']
    return c


def disturbances(kind):
    d = (1-FIVE, F(1), 1+FIVE)
    if kind == "exact":
        yield (F(1),)*6
    elif kind == "visit":
        for first, later in product(d, repeat=2):
            yield (first,)*3 + (later,)*3
    elif kind == "peak":
        yield from product(d, repeat=6)
    else:
        raise ValueError(kind)


def contains(intervals, value):
    return any(lo <= value and (hi is None or value <= hi) for lo, hi in intervals)


def function_grid():
    # Each row counts equally weighted settings. They are not probability estimates.
    for q, g, kind, low in product(SHIFTS, GAINS, ("exact", "visit", "peak"), (HALF, F(1))):
        x, y = signals(q, g)
        budgets = (F(0), FIVE, F(1, 10)) if kind == 'exact' else (FIVE, F(1, 10))
        counts = {e: Counter() for e in budgets}
        for d in disturbances(kind):
            observed = tuple(m*k for m, k in zip(x+y, d))
            early, late = observed[:3], observed[3:]
            model = prepare(S, early, late, low, 2)
            reference = 5*late[1] <= 4*early[1]
            high = 5*late[2] <= 4*early[2]
            for e, cnt in counts.items():
                bounds = model.intervals(e)
                assert contains(bounds, g)   # actual gain and q are in the model by design
                rejects = not contains(bounds, F(1))
                below = all(b is not None and b < 1 for _, b in bounds)
                assert not below or rejects
                cnt['n'] += 1
                cnt['ref_fall'] += int(reference)
                cnt['high_fall'] += int(high)
                cnt['reject_fixed'] += int(rejects)
                cnt['all_scales_below_one'] += int(below)
                cnt['reject_despite_no_ref_fall'] += int(rejects and not reference)
        for e, cnt in counts.items():
            if g == 1:
                assert cnt['reject_fixed'] == cnt['ref_fall'] == cnt['high_fall'] == 0
            if q == 2 and g == THREE and e == FIVE:
                assert cnt['ref_fall'] == 0
                assert cnt['reject_despite_no_ref_fall'] == cnt['n']
            yield dict(input_q=q, response_g=g, error_pattern=kind,
                       allowed_q_min=low, allowed_q_max=2, tolerance=e, **cnt)


def table(rows):
    out = StringIO()
    writer = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main(write=False):
    two_directions()
    print("Fictional balanced example", dict(totals()))
    for name, generator, length in (("selection.csv", selection_grid, 972),
                                    ("signal.csv", function_grid, 112)):
        rows = list(generator())
        assert len(rows) == length
        txt = table(rows)
        if write:
            (HERE/name).write_text(txt, encoding='utf8', newline='\n')
        else:
            assert (HERE/name).read_text(encoding='utf8') == txt, name
        print(name, len(rows), "scenarios", "saved" if write else "checked")
    print("PASS all results are synthetic")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ['--write']):
        raise SystemExit("Usage: simulate.py [--write]")
    main('--write' in sys.argv)
