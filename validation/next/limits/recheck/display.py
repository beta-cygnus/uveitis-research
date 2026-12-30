"""Conditional reconciliation of two printed displays with the control columns."""
import sys
from itertools import product
from control import DA, DIR, Q, decimal, mean, need, records, verify

# Zero-based source pixels, amplitude at top tick, top and bottom tick y,
# then marker centers in ascending strength. Read S1d on the 80 to 0 ticks.
AXES = {
  "1e":  (100,690,990,("968","933.5","938","851.5","822.5","845.5","848.5")),
  "1f":  (400,689,991,("931","841","838","819","803","829","829.5")),
  "S1d": (80,542,778,("756","722","727","642","614","636","639")),
  "S1e": (400,486,780,("710","649.5","651","628","622.5","646","664"))
}


def reading(key,i,px):
    h,t,z,rows = AXES[key]
    y = Q(rows[i])
    # True endpoints over the three coordinates, including an axis check.
    vals = [h*(bottom-dot)/(bottom-top) for top,bottom,dot in
            product((t-px,t+px),(z-px,z+px),(y-px,y+px))]
    need(t+px<y-px and y+px<z-px,"Non-interior mark")
    center = h*(z-y)/(z-t)
    delta = Q(2*px*h,z-t)
    need(min(vals)==center-delta and max(vals)==center+delta,"Coordinate bounds")
    return center,min(vals),max(vals)


def main():
    vals = records()["control",8]
    rows = [("panel","DA","pixels","center_uv","low_uv","high_uv",
             "mean14","mean16","covers14","covers16")]
    for key,i,p in product(AXES,range(7),(2,4,6)):
        w = "a" if key in ("1e","S1d") else "b"
        center,low,high = reading(key,i,p)
        m = mean(v[w][i] for _,v in vals)
        z = m*14/16
        rows.append((key,DA[i],p,*map(decimal,(center,low,high,m,z)),
                     int(low<=m<=high),int(low<=z<=high)))
    verify(DIR/"display.csv",rows,"--write" in sys.argv)
    for key in AXES:
        print(key,"fits at 4px for 14 and 16 slots",
              *[sum(r[j] for r in rows[1:] if r[0]==key and r[2]==4) for j in (-2,-1)])
    for p in (2,4,6):
        ratios = []
        for i in (3,6):
            _,a,A = reading("1e",i,p)
            _,b,B = reading("1f",i,p)
            ref = mean(v["P"][i] for _,v in vals)
            ratios.append(((b-A)/ref,(B-a)/ref))
        need(ratios[0][1]<ratios[1][0],"Not separated")
        print("Fig 1 / 14-slot peak, 0.1 then 30, px",p,
              *[decimal(n) for a in ratios for n in a])
    print("PASS interval and gain checks")


if __name__=="__main__":
    main()
