"""Which recorded observations are lost by requiring a second measurement?"""
from pathlib import Path
import argparse
from fractions import Fraction as F
import json
import sys

HERE=Path(__file__).resolve().parent


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def make(args):
    sys.path.insert(0,str(HERE/'grades'))
    from detection import read_flags
    rows=read_flags(args)
    result=[]
    for category in ['Neither', 'At least one']:
        for oct_cell,clinical in [('0','0'),('1','0'),('0','1'),('1','1')]:
            chosen=[row for row in rows
                    if (row['F']==row['H']=='0')==(category=='Neither')
                    and (row['G'],row['I'])==(oct_cell,clinical)]
            counts=[sum(r.get('R')==s for r in chosen) for s in ('1','0',None)]
            need(sum(counts)==len(chosen),'Unrecognized leak code')
            result.append([category,oct_cell+clinical,*counts])
    return result


def verify(data):
    reference=json.loads((HERE/'grades/detection.json').read_text())['misawa']
    need(len(data)==8 and {tuple(x[:2]) for x in data}==
        {(u,v) for u in ('Neither','At least one') for v in ('00','01','10','11')},'Cells')
    need(all(all(type(s) is int and s>=0 for s in r[2:]) for r in data),'Counts')
    need(sum(r[2] for r in data)==reference['leakage_positive']==50 and
         sum(sum(r[2:4]) for r in data)==reference['leakage_observed']==80,'Leakage marginal')
    for s in reference['cells']:
        need(sum(sum(r[2:]) for r in data if r[1]==s)==reference['cells'][s],'Cell total')
        need(sum(sum(r[2:]) for r in data if r[1]==s and r[0]=='Neither')
             ==reference['cells_if_neither_opacity'][s],'Cell subtotal')
    for name,subset in [('All',data),('Neither opacity',[r for r in data if r[0]=='Neither'])]:
        print(name)
        for tag,call in [('OCT',lambda key:key[0]=='1'),('Clinical',lambda key:key[1]=='1'),
                         ('Either',lambda key:'1' in key)]:
            plus,minus=[[sum(r[i] for r in subset if call(r[1])==condition) for i in (2,3,4)]
                        for condition in [True,False]]
            print(tag,'leakage yes/no/missing when positive',*plus,'when negative',*minus,
                  'discordant',plus[1]+minus[0],'of',sum(plus[:2])+sum(minus[:2]))
            if tag=='OCT' and name=='All':need((plus,minus)==([35,10,27],[15,20,25]),'OCT versus recorded leakage')
            if tag=='Either' and name!='All':
                need(minus==[6,15,19],'No opacity and no reported cells')
                print('Worst-case leakage share',F(minus[0],sum(minus)),F(minus[0]+minus[2],sum(minus)))


def electrical():
    raw=json.loads((HERE/'erg/aggregates.json').read_text(encoding='utf8'))
    diff=[]
    for a,b in zip(raw['erg']['arms'],raw['both']['arms']):
        net=lambda arm:F(arm['sums'][1][2]-arm['sums'][0][2],10)
        m,n=a['n'],b['n']
        all_mean=net(a)/m
        kept=net(b)/n
        left=(net(a)-net(b))/(m-n)
        need(m*all_mean==n*kept+(m-n)*left,'Within-group partition')
        diff.append((all_mean,kept,left))
    x,y,z=[v-u for u,v in zip(*diff)]
    need(y>x>0>z and z==F(-31,20),'Contrasts of changes')
    print('Melbourne signed contrast, all / with / without complete OCT',*[float(s) for s in (x,y,z)])
    print('Shift',float(y-x),'relative percent',float(100*(y/x-1)))


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--misawa',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    fn=HERE/'leakage.json'
    if args.write:
        if not args.misawa:cli.error('Original public workbook required')
        fn.write_text(json.dumps(make(args.misawa),indent=2)+'\n',encoding='utf8',newline='\n')
    rows=json.loads(fn.read_text(encoding='utf8'))
    if args.misawa:
        need(rows==make(args.misawa),'Summaries differ from original workbook')
        print('PASS original opacity, cell and leakage columns')
    verify(rows)
    electrical()


if __name__=='__main__':
    main()
