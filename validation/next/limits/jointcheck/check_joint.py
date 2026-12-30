"""Independent exact polygon check of three nominal dual-wave sensitivity examples."""
from __future__ import annotations
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import argparse
import csv

HERE = Path(__file__).resolve().parent
CAPS = (F(11,10), F(23,20), F(6,5))
WEEKS = (8,12)


def require(b, reason):
    if not b:
        raise ValueError(reason)


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def scales(folder):
    ranks = {}
    for d in read(folder/"scales"/"scales.csv"):
        if (d["panel"],d["log_level"]) != ("DMDnull","0.3"):
            continue
        k = int(d["rank"])
        p,b = map(F,(d["p_uv"],d["b_uv"]))
        require(k not in ranks and d["n_complete_eyes"]=="2" and d["reused"]=="0"
                and 0<p==b-F(d["a_uv"]), "control levels")
        ranks[k]=(p,b)
    require(set(ranks)==set(range(1,13)), "control count")
    def group(seq):
        return tuple(sum(ranks[k][i] for k in seq)/5 for i in (0,1))
    yield "DMDnull", group((1,2,3,4,5)), group((6,7,8,11,12))
    for p,b in ((950,1414),(144,276)):
        yield f"equal_{p}_{b}", (F(p),F(b)), (F(p),F(b))


def changes(folder):
    # Read numerical sources, independent of the primary analysis.
    b = {(int(d["week"]),d["series"]):F(d["da_b_change_uv"])
         for d in read(folder.parents[2]/"mouse"/"means.csv")}
    rows = read(folder.parent/"shayan"/"marks.csv")
    for w,top in ((8,100),(12,50)):
        out = []
        for bar,series in (("A","Reg-2.3"),("B","Vit_D-15")):
            row, = [d for d in rows if (int(d["week"]),d["wave"],d["bar"])==(w,"a",bar)]
            t,d = F(row["top_y"]),F(row["bottom_y"])
            q = sum(top-200*(F(row[f"y{i}"])-t)/(d-t) for i in range(1,11))/10
            y = b[w,series]
            out.append((y-q,y))
        yield w,*out


def solve(R,V,r,v,G):
    """Normalize reciprocal gains into a bounded diamond and intersect one line."""
    pr,br = R
    pv,bv = V
    P,Q,B,C = pr+r[0],pv+v[0],br+r[1],bv+v[1]
    require(G>=1 and min(P,Q,B-P,C-Q)>0,"range")
    # Entries are a,b,c for ax+bz=c. x=hR/(hR+hV), z=1/(hR+hV).
    line = (P+Q,pv-pr,Q)
    zero = (B+C,bv-br,C)
    walls = [(1,-G,0),(1,-1/G,0),(1,G,1),(1,1/G,1)]
    candidates=[]
    a,b,c = line
    for d,e,f in walls+[zero]:
        det = a*e-b*d
        if not det:
            continue
        x,z = (c*e-b*f)/det,(a*f-c*d)/det
        if z<=0 or not (z/G<=x<=G*z and z/G<=1-x<=G*z):
            continue
        m = C-(B+C)*x-(bv-br)*z
        candidates.append((abs(m),z/x,z/(1-x),m))
    # Separate direct check on allowable common corrected P change.
    lo,hi = max(P/G-pr,Q/G-pv), min(P*G-pr,Q*G-pv)
    require(bool(candidates)==(lo<=hi), "line intersection")
    if R == V:
        require(bool(candidates)==(max(P,Q)<=G*G*min(P,Q)), "equal-scale cutoff")
    if not candidates:
        return None
    U,gR,gV,uV = min(candidates)
    if R == V:
        require(U==abs(P*C-Q*B)/(P+Q),"equal-scale formula")
    # u_R = -u_V. Reconstruct changes of P, b and a in original units.
    require(1/G<=gR<=G and 1/G<=gV<=G and abs(uV)==U,"cap")
    require(P/gR-pr==Q/gV-pv, "peak equality")
    require((B+uV)/gR-br==(C-uV)/gV-bv, "b equality")
    require((B-P+uV)/gR-(br-pr)==(C-Q-uV)/gV-(bv-pv), "a equality")
    require(min(B-P+uV,C-Q-uV)>0, "invalid fitted a")
    return U,gR,gV,uV


def independently(R,V,r,v,G):
    """Allow separate gains for each endpoint, with zero offset."""
    def overlap(f):
        z = [(f(X),f(X)+f(y)) for X,y in ((R,r),(V,v))]
        return max(w/G-t for t,w in z) <= min(w*G-t for t,w in z)
    return [overlap(f) for f in (lambda w:w[1]-w[0],lambda w:w[1],lambda w:w[0])]


def tiny_cases():
    s = (F(1),F(5))
    z = (F(0),F(0))
    require(solve(s,s,z,z,F(1))[0]==0,"unit gain")
    require(solve(s,s,z,(F(3),F(0)),F(2))[0]==3,"one-point gain fit")
    require(solve(s,s,z,(F(3),F(0)),F(199,100)) is None,"just outside")
    # Identical raw changes give a zero inside the box at both gains one.
    change = (F(1),F(2))
    require(solve((F(2),F(8)),(F(3),F(9)),change,change,F(2))[0]==0,
            "zero at interior")


def run(folder):
    groups = list(scales(folder))
    chart = list(changes(folder))
    for name,R,V in groups:
        print(name,"(P,B) means", list(map(float,R)),list(map(float,V)))
    for w,r,v in chart:
        print("week",w, "changes (P,B)",r,v)
    rows=[["baseline","week","G","a_alone","b_alone","P_alone","status","minimum_U_uv",
           "g_R","g_V","signed_u_V_uv"]]
    for (name,R,V),(w,r,v),G in product(groups,chart,CAPS):
        solution = solve(R,V,r,v,G)
        alone = independently(R,V,r,v,G)
        require(alone[-1] == (solution is not None), "peak feasibility")
        if solution is not None:
            require(all(alone) and solution[0] > 0, "separate checks or joint offset")
        prefix = [name,str(w),f"{float(G):.2f}", *[str(int(k)) for k in alone]]
        if solution is None:
            rows.append(prefix+["peak_infeasible","","","",""])
        else:
            rows.append(prefix+["fit"]+[f"{float(x):.10f}" for x in solution])
    return rows


def main():
    tiny_cases()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limits",type=Path,default=HERE.parent)
    folder=parser.parse_args().limits.resolve()
    rows=run(folder)
    with (HERE/"examples.csv").open(encoding="ascii",newline="") as f:
        require(list(csv.reader(f))==rows, "result table")
    print("PASS",len(rows)-1,"nominal common-gain cases")


if __name__=="__main__":
    main()
