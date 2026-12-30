"""Independent exact checks of two control scales at G=1.15.

For the ±4 chart, count a constructive subset using ONE choice of measurements
at each time, fixed across every allocation. Compare to the exact peak ceiling.
"""
from itertools import combinations
from math import lcm
from proof import F,DATES,NAMES,require,corners,get_data

N,D = 23,20  # reciprocal upper bound G=N/D


def choose(chart):
    a,b = chart
    r,v = min(a,key=lambda pair:N*N*pair[0]-D*D*pair[1])
    u,z = min(b,key=lambda pair:D*D*pair[1]-N*N*pair[0])
    return u-r,z-v,u,z


def check_limits(x,y,change):
    # Group data are (initial P, initial b). Changes are (rP,vP,rb,vb).
    rp,vp,rb,vb = change
    l,h = x[0]+rp,y[0]+vp
    i,j = x[1]+rb,y[1]+vb
    p,q = y[0]-x[0],y[1]-x[1]
    # The feasible reciprocal gains X and Y lie on hY-lX=p.
    # Check both segment endpoints with common integer denominators.
    if N*p>=D*(h-l):
        X,Y,Z = D*h,N*p+D*l,N*h
    else:
        X,Y,Z = D*h-N*p,D*l,N*l
    m = Y*j-X*i-Z*q
    s = X+Y
    if D*p<=N*(h-l):
        X,Y,Z = N*h,D*p+N*l,D*h
    else:
        X,Y,Z = N*h-D*p,N*l,D*l
    # The normalized offset is linear fractional along the segment.
    return m,s,Y*j-X*i-Z*q,X+Y


def status(bounds,units):
    a,c,b,d = bounds
    c,d = c*units,d*units
    if (a<=15*c or b<=15*d) and (a>=-15*c or b>=-15*d):
        return 2
    if (a<=20*c or b<=20*d) and (a>=-20*c or b>=-20*d):
        return 1
    return 0


def baseline_sets(rows,scale):
    # Each group mean is an integer in units 1/(5*scale).
    inp = [(int(p*scale),int((p+a)*scale)) for a,p in rows]
    groups = [0]*(1<<len(rows))
    for idx in combinations(range(len(rows)),5):
        mask = sum(1<<i for i in idx)
        groups[mask] = (sum(inp[i][0] for i in idx),sum(inp[i][1] for i in idx))
    return groups


def tally(rows,raw,scale,chart):
    groups = baseline_sets(rows,scale)
    changes = [tuple(int(5*scale*x) for x in p) for p in raw]
    # The gain corner X=G,Y=1/G minimizes the peak change contrast.
    # For positive measured peaks it suffices to test N*P_R + D*P_V
    # against the larger date threshold. At X=Y=1 the contrast is positive.
    floor = max(D*D*v-N*N*r for r,v,_,_ in changes)
    def ceil(value):
        return -(-value.numerator//value.denominator)
    def sep_threshold(wave,reverse):
        dates = []
        for a,b in chart:
            pairs = (a,b)[wave]
            if reverse:
                pairs = [(v,r) for r,v in pairs]
            dates.append(min(D*D*v-N*N*r for r,v in pairs))
        return ceil(max(dates)*5*scale/(N-D))
    loA,hiA = [sep_threshold(0,z) for z in (False,True)]
    loB,hiB = [sep_threshold(1,z) for z in (False,True)]
    minA = min(y-x for x,y in filter(None,groups))
    minB = min(y for x,y in filter(None,groups))
    # On these data three of the four separate-endpoint tests are automatic.
    require((N+D)*minA>=max(loA,hiA) and (N+D)*minB>=hiB,"Separate controls")
    for a,b in chart:
        for kind,small in ((a,minA),(b,minB)):
            require(small+5*scale*min(min(r,v) for r,v in kind)>0,"Positive waves")
    for r,v,u,z in changes:
        require(v>r and all(min(x+r,x+v,y+u,y+z,y+u-x-r,y+z-x-v)>20*5*scale
                            for x,y in filter(None,groups)),"End amplitudes")
    total = separate = peak = all_separate = count15 = count20 = 0
    bits = tuple(1<<i for i in range(len(rows)))
    for union in combinations(bits,10):
        both = sum(union)
        for first in combinations(union,5):
            total += 1
            key = sum(first)
            x,y = groups[key],groups[both^key]
            ab = N*x[1]+D*y[1]>=loB
            separate += ab
            if (N-D)*(N*x[0]+D*y[0])<floor:
                continue
            peak += 1
            all_separate += ab
            u = min(status(check_limits(x,y,k),5*scale) for k in changes)
            count15 += u==2
            count20 += u>=1
    return total,peak,separate,all_separate,count15,count20


def run(data,pad):
    chart = [corners(data,w,1,pad) for w in DATES]
    raw = [choose(c) for c in chart]
    total = [0]*6
    for key in NAMES:
        rows = data[-1]["-0.7",key]
        scale = lcm(*(x.denominator for pair in rows+raw for x in pair))
        counts = tally(rows,raw,scale,chart)
        print(pad,key,*counts,flush=True)
        total = [a+b for a,b in zip(total,counts)]
    print(pad,"combined",*total,flush=True)
    return tuple(total)


def upper(data):
    # The support proof in proof.py excludes every joint U<=20 fit here.
    # Check the contrast between that result and the separate tests.
    charts = [[corners(data,w,1,pad) for w in DATES] for pad in (0,4)]
    floors = [max((D*D*v-N*N*r)/(N-D) for r,v,u,z in map(choose,c)) for c in charts]
    counts = [0,0,0]
    for name in NAMES:
        rows = data[-1]["0.3",name]
        for wave in (0,1):
            x = sorted(a+wave*p for a,p in rows)
            smallest = (N*sum(x[:5])+D*sum(x[5:10]))/5
            for chart in charts:
                for pair in chart:
                    xy = pair[wave]
                    require(x[0]+min(min(r,v) for r,v in xy)>0,"Positive endpoint")
                    for swaps in (xy,[(v,r) for r,v in xy]):
                        require((N-D)*smallest>=min(D*D*v-N*N*r for r,v in swaps),
                                "Upper scale a,b check")
        scale = lcm(*(z.denominator for pair in rows for z in pair),*(q.denominator for q in floors))
        t,u = [int(5*scale*q) for q in floors]
        groups = baseline_sets(rows,scale)
        bits = tuple(1<<i for i in range(len(rows)))
        for union in combinations(bits,10):
            both = sum(union)
            for first in combinations(union,5):
                key = sum(first)
                score = N*groups[key][0]+D*groups[both^key][0]
                counts[0] += 1
                counts[1] += score>=t
                counts[2] += score>=u
    require(counts==[6070680,408885,1457384],"Upper separate counts")
    print("Upper a,b separate both allowances, peak-compatible nominal and four pixels",*counts)


if __name__=="__main__":
    data = get_data()
    upper(data)
    print("px, panel, total, peak, a and b separately, three separately, U15 fits, U20 fits")
    require(run(data,0)==(6070680,222350,3850046,222350,6508,222350),"Nominal mismatch")
    require(run(data,4)==(6070680,1224924,3863183,1224924,1224924,1224924),"Four-pixel mismatch")
    print("PASS direct integer counts for both weeks")
