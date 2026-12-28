"""Independent assignment checks and synthetic paired-mouse counterexamples. No cohort recovery."""
from argparse import ArgumentParser
from csv import DictReader
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(DictReader(stream))


def matching(matrix):
    """Largest set of disjoint true entries by augmenting paths."""
    used = {}
    def assign(i,seen):
        for j,ok in enumerate(matrix[i]):
            if ok and j not in seen:
                seen.add(j)
                if j not in used or assign(used[j],seen):
                    used[j] = i
                    return True
        return False
    return sum(assign(i,set()) for i in range(len(matrix)))


def ydata(root):
    marks = rows(root/"mouse/marks.csv")
    caps = rows(root/"errors/centres.csv")
    result = {}
    for r in caps:
        if r["wave"]!="DA_b":
            continue
        w = int(r["week"])
        label = "Reg-2.3" if r["bar"]=="A" else "Vit_D-15"
        ids = [(i["x"],i["y"]) for i in marks if i["figure"]=="4"
               and i["week"]==r["week"] and i["series"]==label]
        assert len(ids)==len(set(ids))==10
        result["first",label,w] = sorted((int(y) for _,y in ids),reverse=True)
        result["second",label,w] = sorted((int(r["y"+str(i)]) for i in range(1,11)),reverse=True)
    return result, caps


# Endpoint rows + microvolt labels independently evaluated at every corner.
CAL = {8:("649.3","882.2",200),10:("1027.9","1276.2",300),12:("1420.2","1668.3",100)}


@lru_cache(None)
def box(w,y,r):
    top,bottom,high = CAL[w]
    vals = []
    for dy,da,db in product((-r,r), repeat=3):
        a,b = F(top)+da,F(bottom)+db
        vals.append(high-(y+dy-a)*(high+300)/(b-a))
    return min(vals),max(vals)


def check_row(row, coords):
    a,b = int(row["earlier"]),int(row["later"])
    if row["sign"]=="loss":
        a,b = b,a
    def at(w):
        return [box(w,y,int(row["radius_px"])) for y in coords[row["read"],row["series"],w]]
    u,v = at(a),at(b)
    lo = [[j[0]-i[1] for j in v] for i in u]
    hi = [[j[1]-i[0] for j in v] for i in u]
    def guaranteed(test):
        return 10-matching([[not test(c) for c in line] for line in lo])
    for m in (0,25,50):
        def meets(c):
            return c>=m if m else c>0
        assert guaranteed(meets)==int(row["min_"+str(m)])
        assert matching([[meets(c) for c in line] for line in hi])==int(row["max_"+str(m)])
    for k,field in enumerate(("least_max_uv","least_second_uv"),1):
        target = F(row[field])
        candidate = min((x for line in lo for x in line),key=lambda x:abs(x-target))
        assert abs(candidate-target)<=F(1,20000)
        assert guaranteed(lambda x:x>=candidate)>=k>guaranteed(lambda x:x>candidate)


# Invented identities only. For each week, indices 0..9 run from the most
# negative to the most positive plotted change. Rows represent five hypothetical
# mice, with arbitrary but fixed side labels across the three columns in time.
WITNESS = {
    "Reg-2.3": {
        8: [(0,2),(1,6),(4,5),(7,8),(3,9)],
        10:[(0,3),(1,4),(2,6),(5,7),(8,9)],
        12:[(1,2),(3,4),(0,9),(5,7),(6,8)]},
    "Vit_D-15": {
        8: [(0,3),(2,5),(1,8),(4,6),(7,9)],
        10:[(0,6),(1,5),(3,4),(2,8),(7,9)],
        12:[(1,2),(0,6),(4,5),(7,8),(3,9)]},
}


def witnesses(root,coords,caps):
    printed = {(r["series"],int(r["week"])):F(r["da_b_change_uv"])
               for r in rows(root/"mouse/means.csv")}
    for name,assign in WITNESS.items():
        bar = "A" if name=="Reg-2.3" else "B"
        values = {}
        for w,pairs in assign.items():
            assert sorted(i for pair in pairs for i in pair)==list(range(10))
            yy = coords["first",name,w]
            zz = [box(w,y,0)[0] for y in yy]
            offset = printed.get((name,w),mean(zz))-mean(zz)
            t,b,h = CAL[w]
            pixel = (F(b)-F(t))/(h+300)
            assert abs(offset*pixel)<1
            z = [x+offset for x in zz]
            avgs = [mean((z[i],z[j])) for i,j in pairs]
            mu = mean(avgs)
            assert mu==printed.get((name,w),mean(zz))
            sem = sqrt(sum((x-mu)**2 for x in avgs)/20)
            row = next(r for r in caps if (r["wave"],r["bar"],int(r["week"]))==("DA_b",bar,w))
            center = F(t)+(h-mu)*pixel
            error = max(abs(float(center)+sign*sem*float(pixel)-float(row[field]))
                        for sign,field in ((-1,"top"),(1,"bottom")))
            assert error<=2
            if (name,w)==("Vit_D-15",10):
                # Place both middle-visit extremes in the same invented mouse.
                # Keep the other visits unchanged. The cap test still passes.
                alt = [(1,2),(3,4),(0,9),(5,6),(7,8)]
                assert sorted(i for pair in alt for i in pair)==list(range(10))
                same = [mean((z[i],z[j])) for i,j in alt]
                same_sem = sqrt(sum((x-mu)**2 for x in same)/20)
                assert max(abs(float(center)+sign*same_sem*float(pixel)-float(row[field]))
                           for sign,field in ((-1,"top"),(1,"bottom")))<=2
            values[w] = avgs
            print(name,w,"mean",round(float(mu),3),"SEM",round(sem,3),"max cap gap px",round(error,3))
        for a,b in ((8,10),(10,12),(8,12)):
            diffs = [y-x for x,y in zip(values[a],values[b])]
            assert all(d*mean(diffs)>0 for d in diffs)
            # A second valid labeling reverses the order of the five week-10
            # mouse labels only and restores mixed directions across mice.
            if 10 in (a,b):
                earlier = values[a][::-1] if a==10 else values[a]
                later = values[b][::-1] if b==10 else values[b]
                alt = [y-x for x,y in zip(earlier,later)]
                assert min(alt)<0<max(alt)


def extrema(coords):
    """Exploratory check of reversals at the two extreme middle-visit markers."""
    for read in ("first","second"):
        for r in (2,3,4):
            def span(w):
                return [box(w,y,r) for y in coords[read,"Vit_D-15",w]]
            center = span(10)
            peak = [max(t[0] for t in center)-max(t[1] for t in span(w)) for w in (8,12)]
            trough = [min(t[0] for t in span(w))-min(t[1] for t in center) for w in (8,12)]
            assert (min(peak)>0)==(r==2)
            assert (min(trough)>0)==(r<=3)
            print(read,r,"px, peak then trough margins vs weeks 8 and 12",
                  [round(float(x),3) for x in peak+trough])


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=HERE.parents[2])
    root = p.parse_args().root
    coords,caps = ydata(root)
    table = rows(HERE/"limits.csv")
    assert len(table)==120
    for row in table:
        check_row(row,coords)
    witnesses(root,coords,caps)
    extrema(coords)
    for row in table:
        if row["earlier"]=="10" or row["later"]=="10":
            assert int(row["min_0"])>0
    print("PASS 120 rows by independent matching, mixed adjacent eye changes and paired witnesses.")


if __name__=="__main__":
    main()
