"""Shayan Fig. 4B, DA b-wave changes. Offline, entirely conditional on common eye records."""
from argparse import ArgumentParser
from csv import DictReader, DictWriter
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parents[2]  # validation/leads/shayan/
N = 10
SERIES = {"A":"Reg-2.3", "B":"Vit_D-15"}
VISITS = (8,10,12)
WINDOWS = ((8,10),(10,12),(8,12))
# Tenths of a pixel, measured rows at upper / lower axis ticks, followed by
# upper tick value in µV. Each lower tick is −300 µV. Rows increase downwards.
TICKS = {8:(6493,8822,200), 10:(10279,12762,300), 12:(14202,16683,100)}


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(DictReader(f))


def data(root, secondary=False):
    out = {}
    if secondary:
        for row in read(root/"errors/centres.csv"):
            if row["wave"]=="DA_b":
                out[row["bar"],int(row["week"])] = [int(row["y"+str(i)]) for i in range(1,11)]
    else:
        labels = {name:b for b,name in SERIES.items()}
        for row in read(root/"mouse/marks.csv"):
            if row["figure"]=="4":
                key = labels[row["series"]],int(row["week"])
                out.setdefault(key,[]).append(int(row["y"]))
    assert set(out)=={(b,w) for b in SERIES for w in VISITS}
    for (b,w), yy in out.items():
        t,u,_ = TICKS[w]
        assert len(yy)==N and all(t+80 < 10*y < u-80 for y in yy)
    return out


def axis(week):
    t,u,high = TICKS[week]
    scale = F(10*(high+300),u-t)
    return scale, F(t,10)+high/scale


def values(dots,bar,week):
    scale,zero = axis(week)
    return sorted((zero-y)*scale for y in dots[bar,week])


def ranked(x,y):
    """Least possible k-th largest y−x at nominal coordinates, k=1..n."""
    assert len(x)==len(y) and x==sorted(x) and y==sorted(y)
    return [max(b-a for a,b in zip(x[d:],y)) for d in range(len(x))]


def event(v,margin):
    return v>=margin if margin else v>0


def upper(x,y,slack,margin):
    # Match the easiest remaining earlier value when a later one is large enough.
    i = 0
    for b in y:
        if i<len(x) and event(b-x[i]+slack,margin):
            i += 1
    return i


def analyses(root):
    for secondary in (False,True):
        dots = data(root,secondary)
        for bar,name in SERIES.items():
            for a,b in WINDOWS:
                old,new = (values(dots,bar,w) for w in (a,b))
                per_pixel = 2*(axis(a)[0]+axis(b)[0])
                for direction,x,y in (("gain",old,new),("loss",new,old)):
                    floor = ranked(x,y)
                    for radius in range(5):
                        slack = radius*per_pixel
                        limits = [v-slack for v in floor]
                        row = dict(series=name,read="second" if secondary else "first",
                                   earlier=a,later=b,sign=direction,radius_px=radius,
                                   least_max_uv=f"{float(limits[0]):.4f}",
                                   least_second_uv=f"{float(limits[1]):.4f}")
                        for m in (0,25,50):
                            lo = sum(event(v,m) for v in limits)
                            hi = upper(x,y,slack,m)
                            assert 0<=lo<=hi<=N
                            row["min_"+str(m)] = lo
                            row["max_"+str(m)] = hi
                        yield {k:str(v) for k,v in row.items()}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=DEFAULT)
    p.add_argument("--write",action="store_true",help="replace local derived summary")
    args = p.parse_args()
    rows = list(analyses(args.root))
    assert len(rows)==120
    path = HERE/"limits.csv"
    if args.write:
        with path.open("w",newline="",encoding="utf-8") as stream:
            out = DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
            out.writeheader()
            out.writerows(rows)
    if rows!=read(path):
        raise ValueError("Interval results differ from limits.csv")
    print("PASS. Both readings, two separate series, three windows and five coordinate allowances.")


if __name__=="__main__":
    main()
