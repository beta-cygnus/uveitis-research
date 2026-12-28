"""Try to break the common-gain approximation using two nonnegative response regions."""
from pathlib import Path
from itertools import product
import argparse
import csv
import io
from response import gain


def run():
    for w,q,s1,s2,n in product((.1,.25,.5), (1.,1.1,1.25,1.5), (0.,.5,.9), (0.,.5,.9), (.7,1.,1.3)):
        local=gain(q,s1,n)
        rest=gain(q,s2,n)
        global_gain=w*local+(1-w)*rest
        changed_share=w*local/global_gain
        # Exact regional loss restoring unchanged global amplitude at fixed gain.
        loss=(global_gain-1)/(w*local)
        common=(global_gain-1)/(w*global_gain)
        if s1==s2:
            assert abs(changed_share-w)<1e-12 and abs(loss-common)<1e-12
        for frac in (0.,.5,1.):
            real=(1-w)*rest+w*local*(1-frac)
            assert abs(real-global_gain*(1-frac*changed_share))<1e-12
            naive=global_gain*(1-frac*w)
            assert abs((real-naive)-w*(1-w)*frac*(rest-local))<1e-12
        if -1e-12<=loss<=1+1e-12:
            assert abs((1-w)*rest+w*local*(1-loss)-1)<1e-12
        yield dict(share=w,q=q,local_s=s1,other_s=s2,n=n,local_gain=local,other_gain=rest,
                   overall_gain=global_gain,reweighted_share=changed_share,
                   offset_if_possible=min(1,loss) if loss<=1+1e-12 else '',
                   offset_using_initial_share=min(1,common) if common<=1+1e-12 else '',
                   full_loss_ratio=(1-w)*rest,full_loss_naive=(1-w)*global_gain)


def waves():
    # Pure illustrative samples. A peak and a common-time sum are different statistics.
    rest=[0.,1.,0.]
    delayed=[0.,0.,.4]
    opposite=[0.,-.2,.3]
    def peak(x):
        return max(a+b for a,b in zip(rest,x))
    assert peak(delayed)==max(rest) and max(delayed)>0
    assert max(rest)/peak(opposite)==1.25
    assert max(rest)+max(delayed)!=peak(delayed)


def check(write=False):
    waves()
    data=list(run())
    assert len(data)==324
    out=io.StringIO(newline='')
    w=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    for d in data:
        w.writerow({k:(f'{v:.12g}' if v!='' else '') for k,v in d.items()})
    p=Path(__file__).resolve().with_name('heterogeneous.csv')
    if write:
        p.write_text(out.getvalue(),encoding='utf-8',newline='\n')
    if p.read_text(encoding='utf-8')!=out.getvalue():
        raise SystemExit("Two-region results differ")
    print("PASS 324 two-region settings and two peak counterexamples")
    for r in data:
        if (r['share'],r['q'],r['n'])==(.25,1.25,1.) and r['local_s']!=r['other_s']:
            print(r['local_s'],r['other_s'],r['offset_if_possible'],r['offset_using_initial_share'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check(p.parse_args().write)
