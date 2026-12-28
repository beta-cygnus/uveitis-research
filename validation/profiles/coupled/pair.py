"""Exact same-input-shift check on two positive response profiles.

Put validation/profiles on sys.path. Both waves see the same ordered strengths,
but each has its own unknown nondecreasing response. See README.md.
"""
from dataclasses import dataclass
from fractions import Fraction as F

import profile_bounds as pb

Span = tuple[F, F | None]  # Restricted to g > 0. None as upper bound means infinity.


@dataclass(frozen=True)
class Cell:
    left: F
    right: F
    include_left: bool
    include_right: bool
    a: Span | None
    b: Span | None
    common: Span | None

    @property
    def example_q(self):
        return (self.left + self.right) / 2


@dataclass(frozen=True)
class Result:
    cells: tuple[Cell, ...]
    order: tuple[bool, bool]
    single: tuple[bool, bool]

    @property
    def gains(self):
        """Exact positive common-g union after eliminating the shared q."""
        return pb.combine(c.common for c in self.cells if c.common is not None)

    @property
    def separate(self):
        return any(c.a is not None and c.b is not None for c in self.cells)

    @property
    def common(self):
        return any(c.common is not None for c in self.cells)

    @property
    def unit(self):
        return any(c.common is not None and c.common[0] <= 1
                   and (c.common[1] is None or 1 <= c.common[1]) for c in self.cells)

    @property
    def status(self):
        if any(self.order):
            return "order"
        if any(self.single):
            return "single"
        if not self.separate:
            return "no_shared_q"
        if not self.common:
            return "no_shared_g"
        return "unit" if self.unit else "free_only"


def _span(cell, h, order_failed):
    if order_failed:
        return None
    lo = cell.low / h
    hi = None if cell.high is None else cell.high * h
    return None if hi is not None and lo > hi else (lo, hi)


def _intersection(a, b):
    if a is None or b is None:
        return None
    lo = max(a[0], b[0])
    hi = min((v for v in (a[1], b[1]) if v is not None), default=None)
    return None if hi is not None and lo > hi else (lo, hi)


def analyze(strengths, xa, ya, xb, yb, qmin, qmax, e):
    """Return all q cells, feasible common scales and the first failure or success.

    x and y are first and second profiles. a and b denote different waves.
    All strengths and peaks must be strictly positive. qmin, qmax bound a
    closed positive range. Relative error e applies separately per peak.
    """
    try:
        s = pb.sequence(strengths)
        h = pb.error_ratio(e)
        a = pb.prepare(s, xa, ya, qmin, qmax)
        b = pb.prepare(s, xb, yb, qmin, qmax)
    except TypeError as exc:
        raise ValueError("expected numeric profiles on a common grid") from exc
    order = a.within > h, b.within > h
    cells = []
    for i, (ca, cb) in enumerate(zip(a.cells, b.cells, strict=True)):
        if (ca.left, ca.right) != (cb.left, cb.right):
            raise RuntimeError("inconsistent input orderings")
        # At a crossing the single-point cell enforces both directions.
        # Other cells include only unshared exterior endpoints of the q range.
        point = ca.left == ca.right
        ga = _span(ca, h, order[0])
        gb = _span(cb, h, order[1])
        cells.append(Cell(ca.left, ca.right, point or i == 0,
                          point or i == len(a.cells)-1, ga, gb, _intersection(ga, gb)))
    single = (not order[0] and not any(c.a for c in cells),
              not order[1] and not any(c.b for c in cells))
    return Result(tuple(cells), order, single)
