"""Reproduce the offline reference and optionally exercise the tool on private source files."""
import argparse
import csv
from fractions import Fraction as F
import importlib.util
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
from statistics import mean
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RETRO=HERE.parent
ROOT=RETRO.parents[1]
sys.path.insert(0,str(RETRO/'grades/sourd'))
from sourd import EYES, BOTH, read, endpoint, require


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(inputs):
    child=subprocess.run(['node',str(HERE/'run.cjs')],input=json.dumps(inputs),text=True,
                         capture_output=True,check=True,timeout=40)
    return json.loads(child.stdout)


def exact_reference(node):
    blocks=read()
    html=(ROOT/'Review.html').read_text(encoding='utf8')
    source=json.loads(re.search(r'const refs=(\{[^\n]+\});',html)[1])
    with (RETRO/'grades/sourd/coverage.csv').open(encoding='utf-8-sig') as f:
        panels=list(csv.DictReader(f))
    require(set(source)==set(BOTH),'Reference conditions')
    expectations=[]
    inputs=[]
    ranges={}
    for s in BOTH:
        ranges[s]=[]
        get=lambda eye,t,k:endpoint(blocks[eye,s,t],k)
        for subset in ('all','central','both'):
            kept=[]
            table=[]
            for key,values in zip(EYES,source[s],strict=True):
                ref=[
                     blocks[key,s,t]['summary'][k][0] for t in (0,10) for k in ('a_uv','response_uv')]
                require([F(str(v)) for v in values]==ref,'Printed summaries')
                tracks=[r for r in panels if (r['track']==key if subset=='central' else r['track'].startswith(key+'.'))]
                require(len(tracks)==(1 if subset=='central' else 2),'Tracks')
                scans=[int(subset=='all' or all(r['week'+str(t)]=='1' for r in tracks)) for t in (0,10)]
                if all(scans):kept.append(key)
                table.append(['A','N'+key[0],'N'+key[0],key[1],*values,*scans])
            require(len(kept)==(3 if subset=='both' else 4),'Roster')
            inputs.append({'rows':table})
            expected=[]
            for k in ('A','response_uv','P'):
                def delta(eye):
                    a,b=get(eye,0,k),get(eye,10,k)
                    return b[0]-a[0],b[1]-a[2],b[2]-a[1]
                aggregate=[mean(mean(delta(e)[j] for e in kept if e[0]==animal) for animal in '12')
                           for j in range(3)]
                expected.append(float(aggregate[0]))
                if k=='response_uv' and subset!='central':
                    pair=[('−' if n<0 else '+')+str((Decimal(abs(n.numerator))/n.denominator).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)) for n in aggregate[1:]]
                    ranges[s].append(' to '.join(pair))
                if subset!='central' and k!='A':
                    print(s,k,subset,*[float(v) for v in aggregate])
            expectations.append((len(kept),expected))
    for s,both in ranges.items():
        require(s+':'+str(both).replace(', ',',') in html,'Repeat boundaries')
    if node:
        for result,(eyes,expected) in zip(run(inputs),expectations,strict=True):
            out=result['joined']['A']
            require(out['eyes']==eyes and out['animals']==2 and out['changes']==expected,'UI reference')
            require(result['qualified']['A']['eyes']==0,'No trace eligibility assumed')
    print('PASS three responses, both OCT rules and unrestricted roster')


def test_book(book):
    cohorts=load('melbourne',RETRO/'erg/audit.py').records(book,None)
    masked=[]
    for k,group in enumerate(cohorts):
        g='AB'[k]
        for i,(fst,lst,linked,both,side) in enumerate(group):
            flags=(1,1) if both else (1,0) if linked else ('?','?')
            v=[float(z) for pair in (fst,lst) for z in (-pair[0],pair[1])]
            masked.append([g,g+str(i),g+str(i),side,*v,*flags])
    result=run([{'rows':masked}])[0]
    for name,counts,target in [('all',(17,15),1.17),('joined',(13,9),2.20),('omitted',(4,6),-1.55)]:
        subset=result[name]
        require(tuple(subset[k]['eyes'] for k in 'AB')==counts,'Counts')
        require(round(subset['BA'][2],2)==target,'Melbourne peak changes')
    print('PASS Melbourne complete ERG roster and two scan subsets')


def test_foci(paths):
    foci=load('s1s2',RETRO/'foci/check.py')
    eyes=foci.read_pdfs(*paths)
    batches=[]
    # Two arbitrary binary encodings for testing only. Neither is a claim
    # about disputed laterality. Production input requires verified sides.
    for side_tags in ('LR','RL'):
        table=[]
        for a,g,role,h,j,b,y,z in eyes:
            mask=side_tags[int(role=='exposed')]
            values=[v/10 for v in (h,j,y,z,b)]
            table.append(['A','X'+str(a),'X'+str(a),mask,'','','','','?','?',*values,*(['?']*6)])
        batches.append({'rows':table,'extended':True,'direction':'lower'})
    one,two=run(batches)
    require(one==two,'Global role switch')
    fields=one['fields']
    require(fields['all']['fall']==[8,13] and fields['all']['other']==[6,11],'Role comparison')
    require(fields['all']['pairs']==[4,1,1,5] and fields['prior']['pairs']==[3,0,3,5],'Dates')
    require(fields['bounds']['end']==[-1,1] and fields['qualified']['n']==0,'No visibility inference')
    print('PASS 24 condition-coded eyes in two role encodings and two reference windows')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--node',action='store_true')
    p.add_argument('--book',type=Path)
    p.add_argument('--foci',type=Path,nargs=2)
    opt=p.parse_args()
    exact_reference(opt.node)
    if opt.book:test_book(opt.book)
    if opt.foci:test_foci(opt.foci)
