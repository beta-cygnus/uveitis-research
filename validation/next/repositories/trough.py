"""Paired amplitude definitions applied to Ahmed et al. Figure 7A (2020).

All row distances are from the independently checked published TIFF.
Computations are exact. The bands concern digitization only.
"""
from fractions import Fraction as F
from itertools import product
from math import ceil


# Before and after mean heights, before and after SD arm lengths, in pixels.
A = ((97.5, 61.5, 44, 26), (199.5, 109.5, 63, 45), (281.5, 202.5, 67, 57))
B = ((193, 142, 32, 38), (250, 155, 61, 35), (372, 206, 57, 35))


def readings(wave, i, r):
    full, span = (200,449) if wave is A else (400,478)
    x, y, s, t = map(F, wave[i])
    # Zero, upper tick, bar rows, cap rows. Positive offsets move downwards.
    offsets = (-r, r) if r else (0,)
    for z, h, a, b, c, d in product(offsets, repeat=6):
        scale = F(full, span + z - h)
        yield ((x+z-a)*scale, (y+z-b)*scale,
               (s+a-c+t+b-d)*scale)


def bounds(i, r):
    changes, ratios, standardized = [], [], []
    for (u,v,s), (a,b,t) in product(readings(B,i,r), readings(A,i,r)):
        x, y = u-a, v-b
        if min(x, y, x-y, s, t) <= 0:
            raise ValueError("Check positivity")
        changes.append(x-y)
        ratios.append(y/x)
        standardized.append((x-y)/(s+t))
    # Sample SD for a difference of four terms is at most the sum of SDs.
    h = min(standardized)
    count = ceil(64*h*h/(8*h*h+7))
    return min(changes), max(changes), min(ratios), max(ratios), count


def order_check(r):
    # The zero cancels in within-panel height differences.
    # Earlier: bright minus dim. Later: dim minus bright.
    low = lambda wave, j: F(wave[2][j])-F(wave[0][j])-2*r
    high = lambda wave, j: F(wave[2][j])-F(wave[0][j])+2*r
    pre = low(B,0)*400/(478+2*r) - high(A,0)*200/(449-2*r)
    post = low(A,1)*200/(449+2*r) - high(B,1)*400/(478-2*r)
    return pre, post


def main():
    for r in (0,3,4):
        rows = [bounds(i,r) for i in range(3)]
        if rows[0][2] <= rows[2][3]:
            raise ValueError("The two conservative ratio intervals overlap")
        if r in (0,3) and [x[-1] for x in rows] != [1,1,4 if not r else 3]:
            raise ValueError("Revisit conditional count")
        print("Radius in pixels", r)
        print("dB | mean drop (uV) | ratio of means | minimum positive count")
        for level, (x,y,lo,hi,k) in zip((-20,-10,0), rows):
            print(level, *(f"{float(v):.6f}" for v in (x,y,lo,hi)), k)
        pre, post = order_check(r)
        if pre<=0 or (post>0) != (r<=3) or (r==3 and post != F(100,5369)):
            raise ValueError("Recheck directional margins")
        print("Order margins in uV", float(pre), float(post))
    print("PASS paired feature, conditional count and scale checks.")


if __name__ == "__main__":
    main()
