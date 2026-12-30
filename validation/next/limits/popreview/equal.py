"""A chart-consistent hypothetical equal-start example. No source linkage."""
from proof import get_data, require, F, G, DATES, dots, SCALES
from statistics import mean
from math import sqrt

A,B = F(52),F(347)
# Five pairs of side ranks in ascending y, per wave and series. The sequence
# gives the five hypothetical mouse slots kept at both dates and in both waves.
PAIRS = {
    (8,"a","A"):((0,7),(1,2),(3,9),(4,8),(5,6)),
    (8,"a","B"):((0,3),(1,6),(2,7),(4,8),(5,9)),
    (8,"b","A"):((0,3),(1,9),(2,7),(4,8),(5,6)),
    (8,"b","B"):((0,3),(1,9),(2,5),(4,7),(6,8)),
    (12,"a","A"):((0,4),(1,3),(2,9),(5,7),(6,8)),
    (12,"a","B"):((0,4),(3,5),(1,6),(2,8),(7,9)),
    (12,"b","A"):((0,3),(1,9),(2,4),(5,6),(7,8)),
    (12,"b","B"):((0,2),(1,5),(3,9),(4,7),(6,8)),
}


def dates(data,w):
    src,old,printed,_ = data
    br,bv = printed[w]
    ratio = (B+bv)/(B+br)
    # hR/hV = ratio. This particular reciprocal-gain choice touches G.
    hr,hv = G,G/ratio
    require(1/G<=hv<=G and 1/G<=hr<=G,"Gains")
    shifts = []
    values = {}
    for wave in "ab":
        hi,lo = SCALES[wave,w]
        ticks = F(4 if w==8 else -4) if wave=="a" else F(0)
        top,bot = (F(src[w,wave,"A"][k])+ticks for k in ("top_y","bottom_y"))
        s = (hi-lo)/(bot-top)
        for i,arm in enumerate("AB"):
            key = w,wave,arm
            px = dots(src[key])
            bar = old[key]
            require(abs(top+hi/s-F(bar["zero"]))<=4,"Zero tick")
            if wave=="a" and arm=="A":
                shift = F("-3.62") if w==8 else F("3.95")
            else:
                wanted = printed[w][i] if wave=="b" else ratio*(A+mean(values["a","A"]))-A
                shift = top+(hi-wanted)/s-mean(px)
            require(abs(shift)<=4,"Marker displacement")
            y = [u+shift for u in px]
            require(all(top<q<bot for q in y),"Boundary")
            slots = PAIRS[key]
            order = [k for pair in slots for k in pair]
            require(sorted(order)==list(range(10)),"Pairing")
            ys = [(y[k]+y[l])/2 for k,l in slots]
            h = (F(bar["bottom"])-F(bar["top"]))/2
            c = (F(bar["bottom"])+F(bar["top"]))/2
            sem2 = sum((m-mean(ys))**2 for m in ys)/20
            eps = 4-abs(c-mean(ys))
            require(eps>=0 and max(0,h-eps)**2<=sem2<=(h+eps)**2,"Error bars")
            shifts.append(float(abs(c-mean(ys)))+abs(sqrt(sem2)-float(h)))
            values[wave,arm] = [hi-(y[k]-top)*s for k in order]
            if wave=="b":
                require(mean(values[wave,arm])==printed[w][i],"Reported b mean")
        z = A if wave=="a" else B
        require(hr*(z+mean(values[wave,"A"]))==hv*(z+mean(values[wave,"B"])),"Corrected means")
    print(w,"a changes",*[round(float(mean(values["a",arm])),5) for arm in "AB"],
          "gains",*[round(float(1/k),6) for k in (hr,hv)],"max cap px",round(max(shifts),6))
    return values


def main():
    data = get_data()
    day = [dates(data,w) for w in DATES]
    for arm in "AB":
        ad = [row["a",arm] for row in day]
        bd = [row["b",arm] for row in day]
        # Set each common baseline high enough for both dates. Distribute
        # the leftover mean uniformly. Hold b at B in each synthetic eye.
        minima = [max(-x,-y,F(0)) for x,y in zip(*ad)]
        a0 = [q+A-mean(minima) for q in minima]
        require(mean(a0)==A and min(a0)>0,"Initial a")
        finals = [(a0[i]+a,B+b) for u,v in zip(ad,bd) for i,(a,b) in enumerate(zip(u,v))]
        require(all(0<a<b for a,b in finals) and max(a0)<B,"Positive wave magnitudes and P")
    print("PASS both weeks, one shared baseline per synthetic eye, exact zero offset")


if __name__=="__main__":
    main()
