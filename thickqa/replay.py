"""Replay an independent measurement check using only the Python standard library."""
import csv
from itertools import combinations_with_replacement
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
PANELS = ("8a","8b","10a","10b","12a","12b")
DOTS = ("dots.csv","bar,id,x_px,y_px,disk_gray,max_center_shift_px")
SCALE = ("scale.csv","bar,zero_y,px_per_um,upper_y,lower_y,next_gray")
CHECK = ("checks.csv","bar,n_dots,visible_mean_um,visible_sem_um,bar_mean_um,bar_sem_um,"
         "visible_mean_px_error,visible_sem_px_error,max_cap_px_error_visible,"
         "overlap_patterns_0.5px,overlap_patterns_1px,overlap_patterns_2px")
WITNESS = ("witnesses.csv","bar,extra_location_ids,hypothetical_pairs,mean_y_px,"
           "five_pair_sem_px,max_cap_px_error")


def read(spec):
    with (HERE/spec[0]).open(encoding="utf-8",newline="") as f:
        rows = list(csv.reader(f))
    if rows[0] != spec[1].split(","):
        raise ValueError("Check table header.")
    return rows[1:]


def pairings(seq):
    if not seq:
        yield ()
        return
    for j in range(1,len(seq)):
        for rest in pairings(seq[1:j]+seq[j+1:]):
            yield ((seq[0],seq[j]),) + rest


PAIRS = tuple(pairings(tuple(range(10))))


def alternatives(ys, high, low):
    # Additional eye values *constrained* to exact overplots of visible dots.
    # Labels identify locations within one bar, never individual eyes.
    n = len(ys)
    target = (low+high)/2
    half = (low-high)/2
    for extra in combinations_with_replacement(range(n),10-n):
        loc = tuple(range(n))+extra
        vals = [ys[j] for j in loc]
        total = sum(vals)
        mid = total/10
        if abs(mid-target) > 2:
            continue  # Cannot meet either cap jointly inside the largest tolerance.
        # For pair sums s_i the squared SEM of the five means is
        # (5 sum(s_i**2) - total**2)/400. All coordinates are integer pixels.
        def residual(pairs):
            ss = sum((vals[i]+vals[j])**2 for i,j in pairs)
            sem = sqrt(5*ss-total*total)/20
            return abs(sem-half), sem, pairs
        _, sem, pairs = min(map(residual, PAIRS))
        err = max(abs(mid-sem-high),abs(mid+sem-low))
        yield (extra, [(loc[i],loc[j]) for i,j in pairs], mid, sem, err)


def calculate():
    dots = read(DOTS)
    scale = read(SCALE)
    if tuple(v[0] for v in scale) != PANELS or set(v[0] for v in dots) != set(PANELS):
        raise ValueError("Unexpected bar label.")
    summary, examples = [], []
    for bar, *numbers in scale:
        zero, step, high, low, next_gray = map(float,numbers)
        recorded = [v for v in dots if v[0]==bar]
        ys = [int(v[3]) for v in recorded]
        n = len(ys)
        if not (1<n<=10 and [int(v[1]) for v in recorded]==list(range(1,n+1))):
            raise ValueError("Unexpected location IDs.")
        if (not high<low or step<=0 or next_gray<=44 or
                any(float(v[4])>44 or int(v[5])>1 for v in recorded)):
            raise ValueError("Check measurement quality.")
        mid, half = (low+high)/2, (low-high)/2
        mu, sem = mean(ys), stdev(ys)/sqrt(n)
        fits = list(alternatives(ys,high,low))
        err = abs(mu-mid)+abs(sem-half)
        counts = [sum(v[-1]<=t for v in fits) for t in (0.5,1,2)]
        summary.append([bar,n,*[round(a,4) for a in (
            (zero-mu)/step, sem/step, (zero-mid)/step, half/step,
            abs(mu-mid), abs(sem-half), err)],*counts])
        for extra,pairs,m,s,e in fits:
            if e <= 1:
                examples.append([bar," ".join(str(i+1) for i in extra) or "-",
                    " ".join(f"{i+1}+{j+1}" for i,j in pairs),round(m,4),
                    round(s,4),round(e,4)])
    return summary, examples


if __name__ == "__main__":
    results = calculate()
    for spec,table in zip((CHECK,WITNESS),results):
        if read(spec) != [list(map(str,r)) for r in table]:
            raise SystemExit("Derived table mismatch.")
    print("PASS. Six bars,",sum(v[1] for v in results[0]),"visible locations,",
          len(results[1]),"conditional overplot witnesses across bars.")
