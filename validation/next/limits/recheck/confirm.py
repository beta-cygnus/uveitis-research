"""Independent replay in direct gain coordinates and Hall deficiencies."""
import csv
from fractions import Fraction as F
from control import DA, DIR, need, records


def feasible(x,y,G,E,strict=False):
    # Positive starts. The term x - E may have either sign.
    lo,hi = 1/G,G
    for a,b in zip(x,y):
        need(a>0,"Positive starts required")
        lo = max(lo,(b-E)/(a+E))
        if a>E:
            hi=min(hi,(b+E)/(a-E))
        elif a<E:
            lo=max(lo,(b+E)/(a-E))
        elif b+E<0 or (strict and b+E==0):
            return False
    if lo>hi:
        return False
    g = (lo+hi)/2
    e = max(abs(v-g*u)/(1+g) for u,v in zip(x,y))
    return e<E if strict else e<=E


def exhaustive(masks):
    # For each subset of the 14 endpoint columns count its distinct neighbors.
    covered=[0]*(1<<len(masks))
    loss=0
    for k in range(1,len(covered)):
        bit=k&(-k)
        covered[k]=covered[k-bit]|masks[bit.bit_length()-1]
        loss=max(loss,k.bit_count()-covered[k].bit_count())
    return loss


def main():
    raw=records()
    with (DIR/"assignment.csv").open(encoding="utf8",newline="") as f:
        table=list(csv.DictReader(f))
    n=0
    for row in table:
        g=F(row["G"])
        e=F(row["exact_E"])
        def group(week):
            return {k:[v[row["wave"]][DA.index(s)] for s in row["strengths"].split()]
                    for k,v in raw["control",week]}
        a,b=group(0),group(8)
        x=row["example_start_for_R_through_AE"].split()
        need(len(set(x))==len(x)==len(b),"Repeated column")
        need(all(feasible(a[i],v,g,e) for i,v in zip(x,b.values())),"Witness failed")
        near={i for j in row["tight_followup"].split() for i,v in a.items() if feasible(v,b[j],g,e,True)}
        need(near==set(row["eligible_start_strict"].split()) and len(near)<len(row["tight_followup"].split()),"Strict obstruction")
        if g==F(11,10) and row["strengths"] in ("30","1 10 30"):
            for d in (0,5,15,30):
                adj=[sum(1<<i for i,x in enumerate(a.values()) if feasible(x,y,g,F(d))) for y in b.values()]
                need(exhaustive(adj)==int(row[f"fail_at_{d}"]),"Hall deficiency")
                n+=1
    need(len(table)==40 and n==16,"Missing cases")
    print("PASS 40 direct gain bounds and 16 exhaustive 14-slot tests")


if __name__=="__main__":
    main()
