"""Construct a matched-eye counterexample. No original eye grades or quality data."""
import argparse
import sys

from compare import MICE, HERE, record, check, csvtext, difference
sys.path.insert(0, str(HERE.parent/'archive'))
from archive import HEADER, audit


def construct(m, exchange=0, both=False):
    """Two hypothetical tracks for each measure. Keep the same orientation for all visits."""
    def pair(total, reverse):
        result = (total//2, (total+1)//2)
        return result[::-1] if reverse else result
    return tuple(pair(v, both and m==exchange)+pair(s, m==exchange) for v,s in record(m))


def compute(histories, week):
    total = drops = rises = joint = 0
    for h in histories:
        for j,(x,y) in enumerate(zip(h,h[1:]),1):
            if week and j != week:
                continue
            for eye in (0,1):
                d, r = y[eye] < x[eye], y[eye+2] > x[eye+2]
                total += 1
                drops += d
                rises += r
                joint += d and r
    return total,drops,rises,joint


def archive_check(histories):
    # Invented 'clear' is an internal software fixture to include all observations.
    # No table of original visibility or absolute electrical responses exists.
    rows=[HEADER]
    for m,h in zip(MICE,histories):
        for visit,x in enumerate(h,1):
            for i,side in enumerate(('L','R')):
                rows.append(f'SYNTH{m},{side},{visit},{x[i]},{x[i+2]},clear,none,,missing')
    data=audit(('\n'.join(rows)+'\n').encode('ascii'),','.join(map(str,range(1,13))))
    assert data['rows']==144 and data['animals']==6 and data['all']['assessable']==[0,0]
    for week,group in enumerate([data['all']]+[r['by_visibility']['clear'] for r in data['by_window_view']]):
        n,d,r,a = compute(histories,week)
        assert all(group[label][0]==value for label,value in zip(('paired','v_drop','s_rise','both'),(n,d,r,a)))
        if week:
            assert group['no_v_drop'][0]==n-d and group['s_rise_no_v_drop'][0]==r-a


def results():
    initial=tuple(construct(m) for m in MICE)
    assert sum(x[-1][2:].count(3) for x in initial)==6
    for swap in range(7):
        trial=tuple(construct(m,swap) for m in MICE)
        placebo=tuple(construct(m,swap,True) for m in MICE)
        for m,h in zip(MICE,trial):
            for (v,s),x in zip(record(m),h):
                assert sum(x[:2])==v and sum(x[2:])==s
                assert abs(x[0]-x[1])<=1 and abs(x[2]-x[3])<=1
                assert min(x)>=0 and max(x[:2])<=4 and max(x[2:])<=3
            for x,y in zip(h,h[1:]):
                assert all((y[i]-x[i])*(y[i+1]-x[i+1])>=0 for i in (0,2))
        archive_check(trial)
        for week in range(12):
            n,d,r,a=compute(trial,week)
            original=compute(initial,week)
            assert (n,d,r)==original[:3] and compute(placebo,week)==original
            value=difference(n,d,r,a)
            yield dict(swap=swap, start=week, intervals=n, drops=d, rises=r, both=a,
                       without_drop=n-d, rise_without_drop=r-a, difference='' if value is None else str(value))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    rows=list(results())
    values={(r['swap'],r['start']):r['difference'] for r in rows}
    for week,original,swapped in ((0,'41/3515','-91/3515'),(11,'9/35','-3/35'),(7,'-1/8','-1/8')):
        assert values[0,week]==original and values[1,week]==swapped, (week,values[0,week],values[1,week])
    assert len(values)==84
    check('relink.csv',csvtext(rows),parser.parse_args().write)


if __name__=='__main__':
    main()
