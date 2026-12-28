"""Fixed-ratio, three-visit feasibility. Independent marker boxes, no identity recovery."""
from argparse import ArgumentParser
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE.parent/"shayan"))
from trough import data as measurements

WEEKS = (8,10,12)
CS = (0,25,50,75,100,125,150,175,200,250,300,400,600,800)
US = (0,5,10,20,25,40,50,75,100,125,150,200)
GROUPS = tuple(product("AB",(1,2),(2,4),(1,-1),("either","higher")))
PANEL = "series,reading,pixels,sign,order,C,U"
HALF = F(1,2)


def bit_ids(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask -= bit


def boxes(group, source):
    bar,reading,pixels,sign,order=group
    out={}
    for w,kind in product(WEEKS,"ab"):
        row=source[kind,bar,w]
        scale=sign if kind=="a" else 1
        d=2*pixels*row[0]
        out[w,kind]=[(v*scale-d,v*scale+d) for v in row[reading+1]]
    unit=lcm(*(x.denominator for row in out.values() for pair in row for x in pair))
    def whole(row):
        return [(int(lo*unit),int(hi*unit)) for lo,hi in row]
    return unit, tuple((whole(out[w,"a"]),whole(out[w,"b"])) for w in WEEKS)


def pieces(x,y,c,u,higher):
    """Intersect the four strip tests on each side of t=1/2.

    Interval endpoints may include the excluded global endpoints. Remove
    pure boundary points here. Atoms below enforce the open global bounds.
    """
    a,b=x
    d,e=y
    ax=max(a,-b)
    ay=max(d,-e)
    diff=max(a-e,d-b)
    if max(ax,ay)>c+u or diff>c or ax+ay>c+2*u:
        return ()
    out=[]
    for side in ((1,) if higher else (1,-1)):
        # p/q <= t <= r/s. All coordinates except t in a common integer unit.
        p,q,r,s=(0,1,1,2) if side==1 else (1,2,1,1)
        for h,k in ((u-ax,c),(u+c-ay,-c),(side*c-diff,-2*side*c),
                    (side*u-a,a+e-2*side*u),(side*u+b,-d-b-2*side*u)):
            # h+k*t >= 0
            if k>0:
                if -h*q>p*k:
                    p,q=-h,k
            elif k<0:
                if h*s < -k*r:
                    r,s=h,-k
            elif h<0:
                break
            if p*s>q*r:
                break
        else:
            if not r or p>=q or (higher and 2*p>=q):
                continue
            out.append((F(p,q),F(r,s)))
    return out


def full_match(edges):
    """Return one perfect matching, or None. IDs run from zero."""
    cols=[-1]*10
    def add(i):
        nonlocal used
        for j in bit_ids(edges[i]&~used):
            if used&(1<<j):
                continue
            used|=1<<j
            if cols[j]<0 or add(cols[j]):
                cols[j]=i
                return True
        return False
    for i in sorted(range(10),key=lambda k:edges[k].bit_count()):
        used=0
        if not add(i):
            return None
    return cols


def supported(edges,cols):
    """Drop edges off every perfect matching using alternating cycles."""
    reach=[0]*10
    for i,m in enumerate(edges):
        reach[i]=sum(1<<cols[j] for j in bit_ids(m))
    for k in range(10):
        for i in range(10):
            if reach[i]&(1<<k):
                reach[i]|=reach[k]
    return [sum(1<<j for j in bit_ids(m) if reach[cols[j]]&(1<<i)) for i,m in enumerate(edges)]


def readings(panels,c,u,higher):
    dates=[]
    for x,y in panels:
        choices={}
        masks=[]
        for i,xi in enumerate(x):
            m=0
            for j,yj in enumerate(y):
                parts=pieces(xi,yj,c,u,higher)
                if parts:
                    m|=1<<j
                    choices[i,j]=parts
            if not m:
                return None
            masks.append(m)
        links=full_match(masks)
        if links is None:
            return None
        masks=supported(masks,links)
        dates.append({(i,j):choices[i,j] for i,row in enumerate(masks) for j in bit_ids(row)})
    return dates


def atoms(dates,higher):
    """Every nonempty intersection contains one of these rational ratios."""
    end=HALF if higher else F(1)
    limits={v for d in dates for parts in d.values() for pair in parts for v in pair}
    candidates={r for d in dates for parts in d.values() for _,r in parts if r<end}
    candidates.add((end+max({F(0)}|{x for x in limits if x<end}))/2)
    ts=sorted(candidates)
    from bisect import bisect_left,bisect_right
    def mask(parts):
        m=0
        for lo,hi in parts:
            m|=(1<<bisect_right(ts,hi))-(1<<bisect_left(ts,lo))
        return m
    return ts,[{k:mask(v) for k,v in d.items()} for d in dates]


def union(vals):
    ret=0
    for v in vals:
        ret|=v
    return ret


def prune(ds):
    """Only allow ratios and matched edges still possible at every visit."""
    while True:
        common=union(ds[0].values())&union(ds[1].values())&union(ds[2].values())
        if not common:
            return None
        new=[]
        for d in ds:
            adj=[0]*10
            for (i,j),m in d.items():
                if common&m:
                    adj[i]|=1<<j
            cols=full_match(adj)
            if cols is None:
                return None
            good=supported(adj,cols)
            new.append({(i,j):m&common for (i,j),m in d.items() if good[i]&(1<<j)})
        if ds==new:
            return new
        ds=new


def link_failure(ds):
    """Same-eye consistency induces bijections between all pairs of panels."""
    rows=[]
    for week,d in zip(WEEKS,ds):
        for slot in range(2):
            marks=[0]*10
            for key,v in d.items():
                marks[key[slot]]|=v
            rows.append((week,slot,marks))
    for k,(week0,wave0,src) in enumerate(rows):
        for week1,wave1,dst in rows[k+1:]:
            if week0==week1:
                continue
            lanes=[sum(1<<j for j,m in enumerate(dst) if m&v) for v in src]
            if full_match(lanes) is None:
                return f"link_{week0}{'ab'[wave0]}_{week1}{'ab'[wave1]}"
    return None


def decision(panels,c,u,higher):
    dates=readings(panels,c,u,higher)
    if dates is None:
        return "visit"
    _,net=atoms(dates,higher)
    lost=link_failure(net)
    if lost:
        return lost
    return "needs_witness"


def compute(group,source):
    """A failed necessary condition rules out the point and lower caps.

    Passing all negative tests is NOT enough. Each lower corner must have
    its own independently checked witness, or the complete replay fails.
    """
    unit,panels=boxes(group,source)
    high=group[-1]=="higher"
    previous=None
    rows=[]
    needed=[]
    for c in CS:
        joint=visit=None
        why="none"
        failed=None
        for u in US:
            if u==previous:
                joint=u
                if visit is None:
                    visit=u
                break
            answer=decision(panels,c*unit,u*unit,high)
            if answer!="visit" and visit is None:
                visit=u
            if answer=="needs_witness":
                needed.append((*group,c,u))
                joint=u
                break
            why=answer
            failed=u
        previous=joint
        rows.append((*group,c,visit,joint,failed,why))
    return rows,needed


def grid(root=ROOT):
    rows=[]
    needed=[]
    source=measurements(root)
    for group in GROUPS:
        table,front=compute(group,source)
        rows.extend(table)
        needed.extend(front)
    assert len(rows)==448 and len(set(needed))==len(needed)
    return rows,needed


def as_csv(header,rows):
    stream=StringIO()
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(header.split(","))
    writer.writerows(rows)
    return stream.getvalue()


def main():
    from verify import verify, HEADER
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true",help="Regenerate grid only after checking fits")
    args=cli.parse_args()
    rows,needed=grid()
    header=PANEL.rsplit(",",1)[0]+",visit_min_U,joint_min_U,last_failed_U,exclusion"
    text=as_csv(header,rows)
    with (HERE/"certificates.csv").open(encoding="ascii",newline="") as f:
        reader=csv.DictReader(f,strict=True)
        assert reader.fieldnames==HEADER
        records=list(reader)
    seen={(r['series'],int(r['reading']),int(r['pixels']),int(r['sign']),r['order'],
           int(r['C']),int(r['U'])) for r in records}
    if seen!=set(needed):
        raise ValueError(("Missing or extra frontier certificates",set(needed)-seen,seen-set(needed)))
    n=verify(records,measurements(ROOT))
    assert n==len(needed)
    file=HERE/"grid.csv"
    if args.write:
        file.write_text(text,encoding="ascii",newline="\n")
    if file.read_text(encoding="ascii")!=text:
        raise ValueError("Published grid differs")
    a=sum(1 for row in rows for u in US if row[6] is not None and u>=row[6])
    b=sum(1 for row in rows for u in US if row[7] is not None and u>=row[7])
    print(f"PASS {len(rows)*len(US)} settings, {n} checked witnesses, "
          f"{a} fit by visit, {b} fit jointly, {a-b} lose the fit")


if __name__=="__main__":
    main()
