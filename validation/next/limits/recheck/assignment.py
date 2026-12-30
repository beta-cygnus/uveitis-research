"""Partial identification for two blocks of unlabelled control measurements."""
from itertools import product
from control import DIR, DA, Q, decimal, need, records, verify
import sys

GAINS = ("1","1.10","1.15","1.20","2")
LEVELS = ((6,),(4,5,6),(3,4,5,6),tuple(range(7)))
MARGINS = (0,5,15,30)


def least(x,y,g):
    # t=1/(1+gain), residual <= E at both dates iff |t(x+y)-x| <= E.
    # All sums here are positive even where a measured peak is negative.
    lo,hi = 1/(1+g), g/(1+g)
    pairs = list(zip(x,(a+b for a,b in zip(x,y))))
    need(len(x)==len(y)>0 and min(b for a,b in pairs)>0,"Unsupported slope")
    need(g>=1,"Gain below one")
    terms = [max(a-b*hi,b*lo-a) for a,b in pairs]
    terms += [abs(a*d-c*b)/(d+b) for j,(a,b) in enumerate(pairs) for c,d in pairs[j+1:]]
    e = max([Q(0)]+terms)
    t = max([lo]+[(a-e)/b for a,b in pairs])
    need(lo<=t<=hi and max(abs(t*b-a) for a,b in pairs)==e,"Peak check")
    return e,1/t-1


def assign(cost,limit,strict=False):
    # Each left vertex is a follow-up slot. Find a maximum matching.
    adj = [[i for i,c in enumerate(row) if c<limit or (not strict and c==limit)] for row in cost]
    owners = {}
    def place(j,seen):
        for i in adj[j]:
            if i in seen:
                continue
            seen.add(i)
            if i not in owners or place(owners[i],seen):
                owners[i] = j
                return True
        return False
    for j in range(len(adj)):
        place(j,set())
    left = set(range(len(cost)))-set(owners.values())
    if left:
        # Alternating reachability produces a Hall obstruction.
        while True:
            right = {i for j in left for i in adj[j]}
            need(right<=set(owners),"Augmenting path")
            grow = {owners[i] for i in right}-left
            if not grow:
                break
            left.update(grow)
        need(len(left)-len(right)==len(adj)-len(owners),"Hall certificate")
    else:
        right=set()
    return {j:i for i,j in owners.items()},sorted(left),sorted(right)


def solve(data,w,levels,g):
    def group(week):
        return [(c,[v[w][i] for i in levels]) for c,v in data["control",week]]
    a,b = group(0),group(8)
    edges = [[least(x,y,g) for i,x in a] for j,y in b]
    cost = [[e for e,h in row] for row in edges]
    vals = sorted(set(z for row in cost for z in row))
    m,n = 0,len(vals)-1
    while m<n:
        t = (m+n)//2
        if len(assign(cost,vals[t])[0])==len(b):
            n=t
        else:
            m=t+1
    e = vals[m]
    full,_,_ = assign(cost,e)
    _,left,right = assign(cost,e,True)
    need(len(full)==len(b) and len(left)>len(right),"Threshold")
    for j,i in full.items():
        h = edges[j][i][1]
        need(1/g<=h<=g and all(abs(y-h*x)<=e*(1+h) for x,y in zip(a[i][1],b[j][1])),
             "Witness")
    failures = [len(b)-len(assign(cost,d)[0]) for d in MARGINS]
    need(all((d<e)==(k>0) for d,k in zip(MARGINS,failures)),"Margins")
    # Return assignments only as an explicit mathematical witness, never ID links.
    ids = lambda x,idx:" ".join(x[i][0] for i in idx)
    return (decimal(e),str(e),*failures,ids(b,left),ids(a,right),
            ids(a,[full[j] for j in range(len(b))]))


def main():
    data=records()
    rows=[("wave","strengths","G","least_E_uv","exact_E",*(f"fail_at_{d}" for d in MARGINS),
           "tight_followup","eligible_start_strict","example_start_for_R_through_AE")]
    for w,levels,gs in product(("P","b"),LEVELS,GAINS):
        res = solve(data,w,levels,Q(gs))
        rows.append((w," ".join(DA[i] for i in levels),gs,*res))
        if w=="P" and (gs=="1.10" or levels==(4,5,6)):
            print(levels,gs,res[0],*res[2:6],res[6],"/",res[7])
    verify(DIR/"assignment.csv",rows,"--write" in sys.argv)
    print("PASS",len(rows)-1,"exact thresholds and strict obstructions")


if __name__=="__main__":
    main()
