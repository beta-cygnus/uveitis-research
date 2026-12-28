"""Exact sensitivity analysis for two strictly positive response profiles.

The same unknown nondecreasing response function is evaluated at strength s
and q*s. A separate scale g multiplies the later entire response. No noise
distribution, retinal mechanism or mapping from a clinical grade is assumed.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache


def number(value):
    try:
        return F(str(value))
    except (ValueError, TypeError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError("expected a finite real number") from exc


def positive(value):
    v = number(value)
    if v <= 0:
        raise ValueError("positive values are required")
    return v


def sequence(values):
    if isinstance(values, (str, bytes)):
        raise ValueError("expected a sequence of numbers")
    return tuple(positive(item) for item in values)


def error_ratio(e):
    e = number(e)
    if not 0 <= e < 1:
        raise ValueError("error must be at least zero and less than one")
    return (1+e)/(1-e)


def error_needed(ratio):
    return (ratio-1)/(ratio+1)


def combine(parts):
    """Union of intervals on g > 0. Zero and None denote open limits."""
    out = []
    for low, high in sorted(parts, key=lambda row: row[0]):
        if not out or (out[-1][1] is not None and low > out[-1][1]):
            out.append((low, high))
        else:
            h = out[-1][1]
            out[-1] = (out[-1][0], None if h is None or high is None else max(h, high))
    return out


@lru_cache(maxsize=128)
def transitions(s):
    # At q = s_i/s_j, the earlier and later inputs coincide. Multiple pairs
    # can exchange their order at once. Record all, including the diagonal.
    groups = {}
    for i, a in enumerate(s):
        for j, b in enumerate(s):
            groups.setdefault(a/b, []).append((i,j))
    return tuple((r, tuple(groups[r])) for r in sorted(groups))


@dataclass(frozen=True)
class Cell:
    left: F
    right: F
    low: F
    high: F | None

    @property
    def example_q(self):
        return (self.left+self.right)/2


@dataclass(frozen=True)
class Profile:
    within: F
    cells: tuple

    def intervals(self, e):
        h = error_ratio(e)
        if self.within > h:
            return []
        valid = []
        for c in self.cells:
            lower = c.low/h
            upper = None if c.high is None else c.high*h
            if upper is None or lower <= upper:
                valid.append((lower, upper))
        return combine(valid)

    def requirement(self, gain=1):
        g = positive(gain)
        def cost(c):
            return max(self.within, c.low/g, g/c.high if c.high is not None else 0)
        best = min(self.cells, key=cost)
        return error_needed(cost(best)), best.example_q

    def order_error(self):
        return error_needed(self.within)


def prepare(strengths,x,y,qmin,qmax):
    """Summarize all ordering cells in the closed q range with prefix/suffix extrema."""
    s,x,y = (sequence(v) for v in (strengths,x,y))
    a,b = positive(qmin),positive(qmax)
    if a>b or not s or len(s)!=len(x) or len(s)!=len(y) or any(i>=j for i,j in zip(s,s[1:])):
        raise ValueError("inconsistent lengths, strengths or illumination range")
    w = F(1)
    for z in (x,y):
        largest = z[0]
        for value in z:
            largest = max(largest,value)
            w = max(w,largest/value)
    pivots = transitions(s)
    lows, highs = [], []
    for _, indices in pivots:
        values = [y[j]/x[i] for i,j in indices]
        lows.append(max(values))
        highs.append(min(values))
    # For q below an input crossing the lower bound on g is active.
    # For q above it the upper bound is active. At equality both apply.
    for i in range(len(lows)-2,-1,-1):
        lows[i] = max(lows[i],lows[i+1])
    for i in range(1,len(highs)):
        highs[i] = min(highs[i-1],highs[i])
    cells = []
    for i,(limit,_) in enumerate(pivots):
        start = max(a,pivots[i-1][0]) if i else a
        stop = min(b,limit)
        if start < stop or (a == b and a < limit and (i==0 or pivots[i-1][0]<a)):
            cells.append(Cell(start,stop,lows[i],highs[i-1] if i else None))
        if a<=limit<=b:
            cells.append(Cell(limit,limit,lows[i],highs[i]))
    last = pivots[-1][0]
    if last<b:
        cells.append(Cell(max(a,last), b, F(0), highs[-1]))
    return Profile(w,tuple(cells))


def accepted(strengths,x,y,qmin,qmax,e):
    return prepare(strengths,x,y,qmin,qmax).intervals(e)


def minimum(strengths,x,y,qmin,qmax,gain=1):
    return prepare(strengths,x,y,qmin,qmax).requirement(gain)[0]


def witness(strengths,x,y,q,g,e):
    """Return (input, response) knots of a feasible curve or raise ValueError."""
    # Also validate inputs before constructing a solution.
    s,x,y=(sequence(v) for v in (strengths,x,y))
    prepare(s,x,y,q,q)
    q,g,e=positive(q),positive(g),number(e)
    error_ratio(e)
    boxes = {}
    for grid, data, shift, scale in ((s,x,1,1),(s,y,q,g)):
        for strength,amp in zip(grid,data):
            boxes.setdefault(strength*shift,[]).append(amp/scale)
    knots=[]
    v=F(0)
    for strength in sorted(boxes):
        v=max(v,max(boxes[strength])/(1+e))
        if v>min(boxes[strength])/(1-e):
            raise ValueError("no nondecreasing response under these assumptions")
        knots.append((strength,v))
    return knots
