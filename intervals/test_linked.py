"""Independent path enumeration and API checks. No downloads."""
from pathlib import Path
from itertools import product
from random import Random
import unittest
import linked
from linked import run, a

HERE = Path(__file__).resolve().parent
SYN = (HERE/"synthetic.csv").read_bytes()
SCHEDULE = "0,7,14"


class Bounds(unittest.TestCase):
    def test_shifted_event(self):
        r = run(SYN, SCHEDULE)['counts']
        self.assertEqual([(x['eligible'],x['recorded'],x['min_windows'],x['max_windows'],
                           x['min_changed_at_min']) for x in r.values()],
                         [(6,4,2,4,2),(4,4,1,4,3),(4,3,1,3,2),(3,3,1,3,2)])
        self.assertEqual([r['any_rise']['min_eyes'],r['any_rise']['max_animals']],[2,3])
        both = SYN.replace(b'SYNTH_2',b'SYNTH_1')
        all_together = run(both,SCHEDULE)['counts']['any_rise']
        self.assertEqual([all_together['min_windows'],all_together['min_eyes'],
                          all_together['min_animals'],all_together['max_animals']],[2,2,1,2])
        self.assertEqual(run(SYN,SCHEDULE,hidden=2)['counts']['any_rise']['min_windows'],1)
        self.assertEqual(run(SYN,SCHEDULE,reader=1)['counts']['any_rise']['min_windows'],0)

    def test_short_paths(self):
        rng=Random(588246)
        for _ in range(380):
            n=rng.randint(2,6)
            v=[rng.randint(0,4) for j in range(n)]
            s=[rng.randint(0,4) for j in range(n)]
            h=rng.randint(0,3)
            g=rng.randint(0,1)
            partial=[rng.choice([True,False]) for j in range(n)]
            drop=rng.randint(1,3)
            rise=rng.randint(1,3)
            erg=[rng.randint(0,100) for j in range(n)]
            pct=rng.randint(1,100)
            view=['partial,unknown' if b else 'clear,none' for b in partial]
            data=(a.HEADER+'\n'+'\n'.join(f'T,R,{j},{v[j]},{s[j]},{view[j]},{erg[j]},good'
                                                for j in range(n))).encode()
            schedule=','.join(map(str,range(n)))
            out=run(data,schedule,drop,rise,pct,h,g)['counts']
            choices=[[k for k in range(5) if any(abs(k-z-b)<=g
                      for b in range((h if part else 0)+1))] for z,part in zip(s,partial)]
            for i,key in enumerate(linked.NAMES):
                allowed=[j for j in range(n-1) if v[j]-v[j+1]>=drop
                       and (i%2==0 or s[j+1]-s[j]>=rise)
                       and (i<2 or (erg[j]>0 and 100*erg[j+1]<=(100-pct)*erg[j]))]
                def events(q):
                    return sum(q[j+1]-q[j]>=rise for j in allowed)
                attainable=[(events(q),sum(x!=y for x,y in zip(q,s))) for q in product(*choices)]
                m=out[key]
                self.assertEqual(min(attainable),(m['min_windows'],m['min_changed_at_min']))
                self.assertEqual(max(attainable)[0],m['max_windows'])
                self.assertEqual((len(allowed),events(s)),(m['eligible'],m['recorded']))

    def test_same_auditor(self):
        for path in (HERE/"synthetic.csv",HERE.parent/"archive"/"synthetic.csv"):
            data=path.read_bytes()
            for v,s,p in product((1,2,4),(1,2,4),(1,20,100)):
                baseline=a.audit(data,SCHEDULE,v,s,p)['all']
                r=run(data,SCHEDULE,v,s,p,0,0)
                self.assertNotIn('SYNTH_',str(r))
                for i,info in enumerate(r['counts'].values()):
                    k=baseline['both' if i<2 else 'joint']
                    self.assertEqual(k,[info['min_windows'],info['min_animals']])
                    self.assertEqual(k,[info['max_windows'],info['max_animals']])
                    self.assertEqual(0,info['min_changed_at_min'])

    def test_no_gap_filling(self):
        single=b'\n'.join(SYN.splitlines()[:4])
        for flag in (b',,ungradable,unknown',b',,missing,absent'):
            v=b'3' if b'ungradable' in flag else b''
            d=single.replace(b'3,1,partial,unknown',v+flag)
            r=run(d,SCHEDULE,hidden=4,reader=4)
            self.assertEqual(r['counts']['any_rise']['eligible'],0)

    def test_long_history(self):
        seq=[a.Visit(4-i%5,i%5,'partial','unknown',100,'good') for i in range(128)]
        data=(a.HEADER+'\n'+'\n'.join(f'T,R,{i},{q.v},{q.s},partial,unknown,100,good'
                                          for i,q in enumerate(seq))).encode()
        result=run(data,','.join(map(str,range(128))),hidden=4)['counts']['any_rise']
        self.assertEqual((result['recorded'],result['min_windows'],result['max_windows']),(102,0,102))

    def test_validation(self):
        for k in ['reader','hidden','v_drop','s_rise','erg_drop']:
            for bad in [1.0,True,False,'1',None,101,-1]:
                with self.assertRaises(a.Invalid):
                    run(SYN,SCHEDULE,**{k:bad})
        with self.assertRaises(a.Invalid):
            run(SYN.replace(b',partial,unknown',b',ungradable,unknown'),SCHEDULE)


if __name__=='__main__':
    unittest.main()
