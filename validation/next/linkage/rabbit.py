"""Selected numerical facts, Mazza et al. Table 3, DOI 10.1167/tvst.7.6.2."""
from fractions import Fraction as Q
from itertools import product

# µV in tenths. One illustrated animal, (experimental OD, fellow OS).
base=(973,850)


def change(a,b,x,y):
    return x/a-1,y/b-1,(x*b)/(y*a)-1


if __name__=='__main__':
    for visit,pair in [('day3',(747,747)),('week4',(1394,1322))]:
        vals=base+pair
        primary=change(*map(Q,vals))
        differences=[change(*(Q(v)+Q(s,2) for v,s in zip(vals,signs)))
                     for signs in product((-1,1),repeat=4)]
        for right,left,ratio in differences:
            if visit=='week4':
                assert left>right>0 and ratio<0
            else:
                assert right < -Q(1,5) < ratio < 0 and left<0
        print(visit,'OD, OS, ratio (%)',*(round(float(100*v),3) for v in primary))
    print('PASS one animal, 32 rounding checks')
