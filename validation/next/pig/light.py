"""Observed matched b-wave steps and deliberate mismatches. One right eye per animal."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from joint import series,flags
from shape import save, read


def change(x,y):
    return f'{float(100*(y/x-1)):.3f}'


def alarm(x,y):
    return int(5*y<=4*x)


def observed():
    tissue={(r['animal'],r['eye']):r for r in read('histology.csv')}
    assert len(tissue)==9 and sum(side=='OD' for animal,side in tissue)==3
    data=series()
    lights={(r['animal'],r['visit'],int(r['step'])):r for r in read('printed.csv')
            if r['eye']=='OD' and r['adapt']=='LA'}
    assert len(lights)==48
    for animal,v in data.items():
        sample=tissue.get((animal,'OD'),{})
        for step in range(1,9):
            if step<=6:
                a,b=(v[t,step][1] for t in ('base','later'))
                issue,small=[int(any(v[t,step][k] for t in ('base','later')))
                             for k in (2,3)]
                measure=f'DA{step}'
            else:
                x,y=(lights[animal,t,step-6] for t in ('base','later'))
                assert x['label']==y['label']
                a,b=Q(x['b_uv']),Q(y['b_uv'])
                # LA timing & orientation checks are verified in audit/geometry.py.
                issue=small=0
                measure='LA_single' if step==7 else 'LA_30'
            yield dict(animal=animal,eye='OD',measure=measure,
                       first_uv=f'{float(a):.2f}',later_uv=f'{float(b):.2f}',
                       pct=change(a,b),drop20=alarm(a,b),
                       timing_or_reversal=issue,review_or_small=small,
                       terminal_atrophy=sample.get('atrophy',''),
                       terminal_retina_cells=sample.get('retina_cells',''))


def shifted():
    for animal,v in series().items():
        for i in range(1,7):
            a,b=v['base',i][1],v['later',i][1]
            for offset in (-1,1):
                j=i+offset
                if 1<=j<=6:
                    y=v['later',j][1]
                    yield dict(animal=animal,from_step=i,to_step=j,
                               fixed_pct=change(a,b),alternative_pct=change(a,y),
                               within_later_pct=change(b,y),
                               fixed_flag=alarm(a,b),alternative_flag=alarm(a,y),
                               lost_flag=int(alarm(a,b) and not alarm(a,y)),
                               added_flag=int(alarm(a,y) and not alarm(a,b)),
                               later_vs_later_flag=alarm(b,y),
                               timing_or_reversal=int(any(v[t,k][2] for t,k in
                                   [('base',i),('later',i),('later',j)])),
                               review_or_small=int(any(v[t,k][3] for t,k in
                                   [('base',i),('later',i),('later',j)])))


def together():
    combined=[]
    s=series()
    for first in (1,2,3):
        all_eyes=set(s)
        reviewed={a for a in s if not flags(first,s[a])[0]}
        resolved={a for a in s if not flags(first,s[a])[1]}
        assert resolved<=reviewed<=all_eyes
        for label,eyes in [('printed',all_eyes),('no_reversal',reviewed),('resolved',resolved)]:
            for bright in (True,False):
                z=[r for r in shifted() if r['animal'] in eyes and
                   min(r['from_step'],r['to_step'])>=first and
                   (r['from_step']<r['to_step'])==bright]
                assert len(z)==len(eyes)*(6-first)
                out=dict(first_step=first,screen=label,
                         direction='brighter' if bright else 'dimmer',
                         animals=len(eyes),comparisons=len(z))
                # An eye may add a flag at one strength and lose it at another.
                for name in ('fixed_flag','alternative_flag','added_flag','lost_flag','later_vs_later_flag'):
                    out[name+'_n']=sum(r[name] for r in z)
                    out[name+'_eyes']=len({r['animal'] for r in z if r[name]})
                assert out['alternative_flag_n']-out['fixed_flag_n']==out['added_flag_n']-out['lost_flag_n']
                combined.append(out)
    return combined


def by_eye():
    for first in (1,2,3):
        fit=[r for r in read('fits.csv') if int(r['first_step'])==first]
        for animal,v in series().items():
            warnings=flags(first,v)
            def changes(t):
                return [v[t,i+1][1]/v[t,i][1] for i in range(first,6)]
            ratios=[v['later',i][1]/v['base',i][1] for i in range(first,7)]
            out=dict(animal=animal,first_step=first,review=int(warnings[0]),
                     review_or_small=int(warnings[1]),
                     opposite=int(min(ratios)<1<max(ratios)),
                     any_drop20=int(min(ratios)<=Q(4,5)),
                     any_rise20=int(max(ratios)>=Q(6,5)),
                     both20=int(min(ratios)<=Q(4,5) and max(ratios)>=Q(6,5)),
                     base_brighter_drop20=int(min(changes('base'))<=Q(4,5)),
                     later_brighter_drop20=int(min(changes('later'))<=Q(4,5)))
            for r in fit:
                if r['animal']==animal:
                    out[r['shift']+'_'+r['gain']]=r['fit10']
            yield out


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    for name,n,generate in [('changes.csv',96,observed),('shifted.csv',120,shifted),
                            ('screens.csv',18,together),('animal.csv',36,by_eye)]:
        table=list(generate())
        assert len(table)==n
        save(name,table,args.write)
    assert alarm(Q(100),Q(80)) and not alarm(Q(100),Q('80.01'))
    assert [(r['animals'],r['comparisons']) for r in together()
            if r['direction']=='brighter' and r['screen']=='resolved']==[(0,0),(9,36),(11,33)]
    print('PASS 96 matched observations, 120 strength substitutions and 18 cohort summaries')


if __name__=='__main__':
    main()
