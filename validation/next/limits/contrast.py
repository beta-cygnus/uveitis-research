"""Feasible group changes, keeping the axis ticks shared between groups."""
from csv import DictReader, writer
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import io
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WEEKS = (8, 10, 12)
SCALE = {"a": [(100, -100), (150, -100), (50, -150)],
         "b": [(200, -300), (300, -300), (100, -300)]}


def need(ok, why):
    if not ok:
        raise ValueError(why)


def read(file):
    with file.open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def save(file, rows, write):
    buf = io.StringIO()
    writer(buf, lineterminator="\n").writerows(rows)
    if write:
        file.write_text(buf.getvalue(), encoding="utf8", newline="\n")
    need(file.read_text(encoding="utf8") == buf.getvalue(), f"Stale table {file.name}")


def source():
    ref = {(r["week"], r["bar"], r["wave"][-1]): r for r in read(ROOT/"errors/centres.csv")
           if r["wave"].startswith("DA_")}
    m = {}
    for r in read(HERE.parent/"shayan/marks.csv"):
        w, bar, wave = (r[k] for k in ("week", "bar", "wave"))
        second = ref[w, bar, wave]
        top, bot = (F(r[k]) for k in ("top_y", "bottom_y"))
        for j, row in enumerate([r, second], 1):
            y = sum(F(row["y"+str(i)]) for i in range(1,11))/10
            m[int(w), wave, j, bar] = top, bot, y
    b = {(int(row["week"]), row["series"]): F(row["da_b_change_uv"])
         for row in read(ROOT/"mouse/means.csv")}
    need(len(m)==24 and len(b)==4, "Wrong panel set")
    return m, {w:(b[w,"Reg-2.3"], b[w,"Vit_D-15"]) for w in (8,12)}


M, PAPER = source()


@lru_cache(None)
def pairs(w, wave, j, px, anchor):
    """Return possible mean changes as (Reg, Vit) at extremal coordinates."""
    hi, lo = SCALE[wave][WEEKS.index(w)]
    t, b, r = M[w, wave, j, "A"]
    t2, b2, v = M[w, wave, j, "B"]
    need((t,b)==(t2,b2) and t+2*px<min(r,v)<=max(r,v)<b-2*px, "Axis mismatch")
    if wave=="b" and anchor and w in PAPER:
        # Reported means rounded to 0.1 µV. All corners achievable by
        # translating the dots at fixed original axis within ±2 pixels.
        rr, vv = PAPER[w]
        eps = F(1,20) if px else 0
        out = tuple((rr+i*eps,vv+k*eps) for i,k in product((-1,1), repeat=2))
        for row in out:
            for value, y in zip(row, (r,v)):
                need(abs(t+(hi-value)*(b-t)/(hi-lo)-y)<2, "Printed mean mismatch")
        return out
    out = set()
    for dt, db, dr, dv in product((-px, px), repeat=4):
        scale = (hi-lo)/(b+db-t-dt)
        out.add((hi-(r+dr-t-dt)*scale, hi-(v+dv-t-dt)*scale))
    return tuple(sorted(out))


@lru_cache(None)
def points(w, j, px, anchor=True, target="peak"):
    a = pairs(w,"a",j,px,False)
    b = pairs(w,"b",j,px,anchor)
    if target=="b":
        return b
    if target=="a":
        return a
    need(target in ("peak","opposite"), "Bad wave")
    s = 1 if target=="peak" else -1
    return tuple((rb-s*ra, vb-s*va) for (ra,va),(rb,vb) in product(a,b))


@lru_cache(None)
def combined(w,px,target="peak",anchor=True):
    return tuple(set(points(w,1,px,anchor,target)) | set(points(w,2,px,anchor,target)))


def summary(ps):
    cols = (tuple(x for x,y in ps), tuple(y for x,y in ps), tuple(y-x for x,y in ps))
    return tuple(z for c in cols for z in (min(c), max(c)))


def main():
    tab = [("week","reading","pixels","source","quantity",
            "reg_low","reg_high","vit_low","vit_high","contrast_low","contrast_high")]
    for w, px, target in product(WEEKS, (0,2,4), ("a","b","peak","opposite")):
        for anchor in ((False,True) if w in PAPER and target!="a" else (False,)):
            for j in (1,2):
                s = summary(points(w,j,px,anchor,target))
                if target != "a":
                    need(s[4]>0, "Unexpected sign")
                tab.append((w,j,px,"reported b" if anchor else "chart",target,
                            *[f"{float(v):.8f}" for v in s]))
        if px==4 and target=="peak":
            a = summary(combined(w,px,target))
            if w in PAPER:
                need(a[1]<0<a[2], "Different sign check failed")
            print(w, "Reg low/high, Vit low/high, contrast low/high (µV)",
                  *[f"{float(v):.3f}" for v in a])
    save(HERE/"contrast.csv",tab,"--write" in sys.argv)
    print("PASS",len(tab)-1,"source and endpoint combinations")


if __name__=="__main__":
    main()
