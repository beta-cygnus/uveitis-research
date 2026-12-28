"""Independent full enumeration of bilateral visit corrections. No original model imports."""
import argparse
import csv
from fractions import Fraction
from functools import lru_cache
from itertools import pairwise, product
from pathlib import Path

TESTS = tuple(product(("total","omit_S","omit_SR","vitreous"),(1,2)))
WIDTH = 21  # 7 bits each for joint, falling, joint at both readings. Cohort size 66.
EYES = range(5)
EXTREMES = {"base": (10,12,10,12), "linked": (9,13,8,8), "together": (2,13,1,1)}


def require(ok,why):
    if not ok:
        raise ValueError(why)


def load(folder):
    with (folder / "projection.csv").open(encoding="utf8",newline="") as f:
        raw = {(q["mouse"],int(q["week"])):tuple(int(q[k]) for k in
               ("three","structure","vitreous","layer")) for q in csv.DictReader(f)}
    data = [[raw[f"M{m}",w] for w in range(1,13)] for m in range(1,7)]
    # Recorded S contributes no restriction on a one-grade offset when
    # recorded <=3, hypothetical <=4. Verify a feasible terminal allocation.
    require(all(0<=s<=6 and 0<=v<=8 for t in data for _,s,v,_ in t),"Grade range")
    require([t[-1][1] for t in data]==[5,5,5,6,5,3],"Terminal totals")
    return data


def read(v,extra):
    other,s,b,r = v
    s += extra
    return (other+s+b+r,other+b+r,other+b,b),s


def flags(v,w,a,b):
    x,s = read(v,a)
    y,t = read(w,b)
    for p,q in zip(x,y):
        for k in (1,2):
            yield int(p-q>=k),int(p-q>=k and t-s>=k)


def edge(v,w,a,b):
    word = 0
    old = flags(v,w,0,0)
    for i,((_,was),(fall,both)) in enumerate(zip(old,flags(v,w,a,b))):
        word |= (both+128*fall+16384*both*was) << (WIDTH*i)
    return word


@lru_cache(None)
def choices(v,u):
    # (vitreous on first side, offset on that side). Other side by subtraction.
    return frozenset((x,a) for x,a in product(EYES,(0,1)) if v-x in EYES and
                     u-a in (0,1) and x>=2*a and v-x>=2*(u-a))


@lru_cache(None)
def advance(old,v,u,w,b,together):
    # The new V difference on side 1 is d. Side 2 has difference (w-v)-d.
    # The sign of an offset change imposes an integer interval on d.
    allowed = set()
    for x,a in old:
        for y,c in choices(w,b):
            left,right = c-a, (b-c)-(u-a)
            lo,hi = (min(0,w-v),max(0,w-v)) if together else (-4,4)
            if left>0:
                lo=max(lo,1)
            if left<0:
                hi=min(hi,-1)
            if right>0:
                hi=min(hi,w-v-1)
            if right<0:
                lo=max(lo,w-v+1)
            if lo <= y-x <= hi:
                allowed.add((y,c))
    return frozenset(allowed)


def complete(t,mode):
    # Enumerate every admissible word of 12 bilateral offsets. Keep all
    # possible side assignments of its prefix. Never optimize at a prefix.
    menus = [range(1+min(2,z[2]//2)) for z in t]
    links = [{(a,b):edge(v,w,a,b) for a,b in product(menus[i],menus[i+1])}
             for i,(v,w) in enumerate(pairwise(t))]
    end = {}
    count = 0
    def walk(i,a,possible,score,used):
        nonlocal count
        if i==11:
            count+=1
            end[score] = min(used,end.get(score,145))
            return
        v,w = t[i][2],t[i+1][2]
        for b in menus[i+1]:
            after = True if mode=="base" else advance(possible,v,a,w,b,mode=="together")
            if after:
                walk(i+1,b,after,score+links[i][a,b],used+b)
    for a in menus[0]:
        walk(0,a,choices(t[0][2],a),0,a)
    return end,count


def cohort(results,index):
    table = {0:0}
    for full in results:
        # Collapse different histories with the same completed trial tallies.
        sparse = {}
        for key,cost in full.items():
            part = (key>>(index*WIDTH))%2**WIDTH
            sparse[part] = min(cost,sparse.get(part,145))
        both = {}
        for p,q in product(table,sparse):
            cost = table[p]+sparse[q]
            both[p+q] = min(cost,both.get(p+q,145))
        table = both
    return [(u%128,(u//128)%128,u//16384,c) for u,c in table.items()]


def summary(table,budget):
    n0,d0,kept,_ = next(row for row in table if row[-1]==0)
    require(kept==n0,"Incorrect original-event flag")
    pts = [(n,d,r,c) for n,d,r,c in table if c<=budget]
    require(all(d>0 for n,d,r,c in pts),"Denominator could vanish")
    ratios = [(Fraction(n,d),d,n) for n,d,r,c in pts]
    _,dl,nl = min(ratios,key=lambda p:(p[0],-p[1]))
    _,dh,nh = max(ratios)
    return dict(original_N=n0,original_D=d0,
                min_N=min(p[0] for p in pts),max_N=max(p[0] for p in pts),
                min_D=min(p[1] for p in pts),max_D=max(p[1] for p in pts),
                min_ratio_N=nl,min_ratio_D=dl,max_ratio_N=nh,max_ratio_D=dh,
                max_new=max(n-r for n,d,r,c in pts),max_lost=max(n0-r for n,d,r,c in pts),
                min_edits_to_zero=min((c for n,d,r,c in pts if n==0),default=""))


def local(data):
    # Return all possible shifts for k=1,2 in total, under base eligibility.
    candidates = {1:{},2:{}}
    for m,t in enumerate(data,1):
        for w,(x,y) in enumerate(pairwise(t),1):
            for k in (1,2):
                shift = set()
                for a,b in product(range(1+min(2,x[2]//2)),range(1+min(2,y[2]//2))):
                    before,s = read(x,a)
                    after,r = read(y,b)
                    require(before[0]-after[0]+r-s==before[1]-after[1],"Cancellation")
                    if before[0]-after[0]>=k and r-s>=k:
                        shift.add(a-b)
                if shift:
                    require(x[2]>y[2],"Unexpected V direction")
                    candidates[k][m,w] = shift
    require(candidates[2]=={} and len(candidates[1])==10,"Unexpected edge set")
    used = {(m,w+offset) for m,w in candidates[1] for offset in (0,1)}
    require(len(used)==20,"Shared endpoints")
    expect = {(1,6):-1,(2,6):-2,(2,9):-1,(3,6):-1,(3,9):-1,
              (4,3):-1,(4,9):1,(4,11):-1,(5,3):-1,(6,5):0}
    require(candidates[1]=={p:{d} for p,d in expect.items()},"Unexpected offset")


def recheck_edits(data,folder):
    # Compare changes to the whole roster of intervals, without shift tables.
    def measure(t,corrected_week):
        return [list(flags(x,y,int(w==corrected_week),int(w+1==corrected_week)))
                for w,(x,y) in enumerate(pairwise(t),1)]
    single=[]
    earlier=[]
    for m,t in enumerate(data,1):
        base=measure(t,0)
        for w,v in enumerate(t,1):
            if v[2]<2:
                continue
            changed=measure(t,w)
            for i,(key,k) in enumerate(TESTS):
                diffs=[(j,b[i][0]-a[i][0],b[i][1]-a[i][1]) for j,(a,b) in
                       enumerate(zip(base,changed),1) if a[i]!=b[i]]
                if diffs:
                    single.append([f"M{m}",w,key,k,"|".join(str(q[0]) for q in diffs),
                                   sum(z for _,z,_ in diffs),sum(z for _,_,z in diffs),
                                   sum(z>0 for _,_,z in diffs),sum(z<0 for _,_,z in diffs)])
        for w,(a,b) in enumerate(pairwise(t),1):
            names=[key for (key,k),(_,n) in zip(TESTS,base[w-1]) if k==1 and n]
            if not names:
                continue
            s=b[1]-a[1]
            change=sum(b)-sum(a)
            def enough(h):
                # One affected eye may take the largest earlier V and lowest later V.
                # For two, both need at least h and one point of decrease each.
                if s==1:
                    return min(a[2],4)>=h and min(a[2],4)>max(0,b[2]-4)
                return s==2 and a[2]>=2*h and a[2]-b[2]>=2
            require(enough(2),"Cannot hold the two corrected grades flat")
            earlier.append([f"M{m}",w,w+1,"|".join(names),change,s,s,change-s,
                            int(enough(3)),int(enough(4))])
    for name,expected in (("earlier",earlier),("single",single)):
        with (folder/(name+".csv")).open(encoding="utf8",newline="") as f:
            actual=list(csv.reader(f))[1:]
        require(actual==[list(map(str,r)) for r in expected],name+" changes disagree")
    print("Checked",len(earlier),"earlier repairs and",len(single),"single-edit rows.")


def main(folder):
    data = load(folder)
    local(data)
    recheck_edits(data,folder)
    with (folder/"visibility.csv").open(encoding="utf8",newline="") as f:
        records = {(a["setting"],a["score"],int(a["k"]),int(a["budget"])):a
                   for a in csv.DictReader(f)}
    checked = 0
    for mode in ("base","linked","together"):
        states,nwords = zip(*(complete(t,mode) for t in data))
        print(mode,"admissible mouse histories",nwords)
        for i,(name,k) in enumerate(TESTS):
            full = cohort(states,i)
            for budget in (0,1,2,3,6,9,144):
                counts = summary(full,budget)
                if mode!="together":
                    old=records[mode,name,k,budget]
                    require(all(old[key]==str(value) for key,value in counts.items()),
                            f"Mismatch for {mode} {name} k={k} budget={budget}")
                    checked+=1
                if name=="total" and k==1 and budget==144:
                    a,b,min_cost,ratio_cost=EXTREMES[mode]
                    require(a==counts["max_N"] and a==counts["max_ratio_N"]
                            and b==counts["max_ratio_D"],"Unexpected endpoint")
                    require(min(d-n for n,d,r,c in full)==b-a,"Nonjoint floor")
                    require(min(c for n,d,r,c in full if n==a)==min_cost,"Count budget")
                    require(min(c for n,d,r,c in full if b*n==a*d)==ratio_cost,"Ratio budget")
                    if mode=="together":
                        require((counts["min_D"],counts["max_D"],counts["min_N"])==(12,16,0),
                                "Together restriction")
                    print(mode,"maximum",str(a)+"/"+str(b),"at",ratio_cost,"edits")
    require(checked==112,"Expected visibility scenarios")
    print("Matched all",checked,"published base/linked rows.")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base",type=Path,default=Path(__file__).resolve().parents[1])
    main(p.parse_args().base)
