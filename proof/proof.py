"""Verify strict explanation limits by exact event subsets and shortest paths."""
from argparse import ArgumentParser
from csv import DictReader, DictWriter
from functools import lru_cache
from heapq import heappop, heappush
from io import StringIO
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = ("free", "a", "b", "c", "ac", "bc")


def load(src):
    def read(name):
        with (src/name).open(newline="", encoding="utf-8-sig") as f:
            return list(DictReader(f))
    bank = {(r["panel"], r["mouse"], r["path"]):tuple(int(r[f"w{t}"]) for t in range(1,13))
            for r in read("paths.csv")}
    def series(r):
        return tuple(bank[r["panel"], "M"+str(j), k]
                     for j,k in enumerate(r["paths"].split("|"),1))
    rows = read("readings.csv")
    v, = (series(r) for r in rows if r["panel"]=="A3a")
    s = {int(r["reading"]):series(r) for r in rows if r["panel"]=="A2d"}
    if len(v)!=6 or sorted(s)!=list(range(1,9)) or any(len(q)!=6 for q in s.values()):
        raise ValueError("Expected one V and eight S series in six mice")
    return {i:tuple(tuple(zip(a,b)) for a,b in zip(v,m)) for i,m in s.items()}


def split(x, cap):
    return tuple((p,x-p) for p in range(max(0,x-cap), min(cap,x)+1))


@lru_cache(None)
def states(v, s, limit, cut):
    # Label the eyes 0 and 1 consistently. Store (v0,v1,s0,s1,t0,t1).
    out = []
    for a,b in product(split(v,4), split(s,3)):
        hi = [min(4,y+limit) if x>=cut else y for x,y in zip(a,b)]
        for t0 in range(b[0],hi[0]+1):
            for t1 in range(b[1],hi[1]+1):
                out.append((a+b+(t0,t1), int(t0>b[0])+int(t1>b[1])))
    return tuple(out)


@lru_cache(maxsize=250000)
def signs(x,y):
    # If a structural score falls, the strict event already fails.
    opposite = (x[0]-y[0])*(x[1]-y[1]) < 0 or (x[2]-y[2])*(x[3]-y[3]) < 0
    drop0, drop1 = y[4]<x[4], y[5]<x[5]
    added = (drop0 and y[2]>=x[2]) or (drop1 and y[3]>=x[3])
    explained = (x[4:]==y[4:] and
                 (y[2]==x[2] or (y[2]>x[2] and y[0]<x[0])) and
                 (y[3]==x[3] or (y[3]>x[3] and y[1]<x[1])))
    return opposite, added, drop0 or drop1, explained


def marked(path):
    return tuple(j for j,(x,y) in enumerate(zip(path,path[1:])) if y[0]<x[0] and y[1]>x[1])


def shortest(layers, flags, case, terminal):
    # Dijkstra on mouse states with fixed accept/reject masks for marked transitions.
    # Each arc into a given state charges exactly the same nonnegative arrival fee.
    # Thus the first admissible predecessor popped gives a minimum-cost path to it.
    # Retire it from this layer's candidates immediately. Fees depending on the
    # predecessor would invalidate this simplification.
    pending = list(layers)
    if pending:
        pending[-1] = [z for z in pending[-1] if z[0][2:4].count(3)==terminal]
    last = len(layers)-1
    queue = [(0,-1,(),())]
    while queue:
        # Within cost and layer, sort by trail so the first predecessor gives
        # the same least trail on ties. Keep the terminal state as final tie key
        # ahead of the trail, as in the original full-queue search.
        cost, j, _, trail = heappop(queue)
        if j==last:
            return cost, trail
        if not pending[j+1]:
            continue
        rejected = []
        for item in pending[j+1]:
            x, fee = item
            if j>=0:
                opposite, added, drop, ok = signs(trail[-1],x)
                if (("c" in case and opposite) or ("a" in case and added) or
                    ("b" in case and drop) or (j in flags and ok!=flags[j])):
                    rejected.append(item)
                    continue
            heappush(queue,(cost+fee,j+1,x if j+1==last else (),trail+(x,)))
        pending[j+1] = rejected
    return None


def audit(path, witness, flags, case, limit, cut, terminal):
    """Direct reconstruction of every feasible witness with independently stated tests."""
    cost, trail = witness
    if len(path)!=len(trail) or trail[-1][2:4].count(3)!=terminal:
        raise ValueError("Length or terminal constraint")
    changed = 0
    for i,z in enumerate(trail):
        v,s,t = z[:2],z[2:4],z[4:]
        if (sum(v),sum(s))!=path[i]:
            raise ValueError("Recorded totals")
        for x,y,w in zip(v,s,t):
            if not (0<=x<=4 and 0<=y<=3 and y<=w<=4 and w-y<=limit and (w==y or x>=cut)):
                raise ValueError("Visit outside model")
            changed += w>y
        if i==0:
            continue
        d = [x-y for x,y in zip(z,trail[i-1])]
        if "c" in case and any(min(q)<0<max(q) for q in (d[:2],d[2:4])):
            raise ValueError("Opposing sides")
        if "a" in case and any(x<0<=y for x,y in zip(d[4:],d[2:4])):
            raise ValueError("New decline")
        if "b" in case and min(d[4:])<0:
            raise ValueError("Decline")
        if i-1 in flags:
            ok = (d[4:]==[0,0] and min(d[2:4])>=0 and
                  all(s==0 or v*s<0 for v,s in zip(d[:2],d[2:4])))
            if flags[i-1]!=ok:
                raise ValueError("Strict event mismatch")
    if changed != cost:
        raise ValueError("Eye-visit cost")


@lru_cache(None)
def local(path, limit, cut, case, terminal):
    selections = marked(path)
    layers = [states(v,s,limit,cut) for v,s in path]
    answers = []
    for bits in product((False,True), repeat=len(selections)):
        flags = dict(zip(selections,bits))
        w = shortest(layers,flags,case,terminal)
        if w is not None:
            audit(path,w,flags,case,limit,cut,terminal)
            answers.append((sum(bits),w[0]))
    if answers:
        return min(answers)[0], max(answers)[0], min(cost for n,cost in answers if n==max(answers)[0])
    return None


def solve(cohort,limit,cut,case,end=6):
    choices = [set(q.count(3) for q in split(path[-1][1],3)) for path in cohort]
    all_bounds = []
    for totals in product(*choices):
        if sum(totals)!=end:
            continue
        values = [local(path,limit,cut,case,j) for path,j in zip(cohort,totals)]
        if all(values):
            all_bounds.append(tuple(map(sum,zip(*values))))
    if not all_bounds:
        return None
    hi = max(x[1] for x in all_bounds)
    return min(x[0] for x in all_bounds), hi, min(c for _,m,c in all_bounds if m==hi)


def table(src):
    data = load(src)
    out = StringIO()
    writer = DictWriter(out, fieldnames="reading case cap cut marked feasible minimum maximum min_eye_visits_at_max".split(),
                        lineterminator="\n")
    writer.writeheader()
    for reading,case,cap,cut in product(sorted(data),CASES,(1,2),range(1,5)):
        cohort = data[reading]
        result = solve(cohort,cap,cut,case)
        a,b,c = result if result is not None else ("","","")
        writer.writerow(dict(reading=reading,case=case,cap=cap,cut=cut,marked=sum(len(marked(p)) for p in cohort),
                             feasible=int(result is not None),minimum=a,maximum=b,min_eye_visits_at_max=c))
    return out.getvalue()


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=HERE.parent/"source")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    output = table(args.source)
    ref = HERE/"proof.csv"
    if args.write:
        ref.write_text(output, encoding="utf-8", newline="")
    if output!=ref.read_text(encoding="utf-8"):
        raise SystemExit("Different result table")
    print("PASS 384 strict explanations and eye-visit minima")
