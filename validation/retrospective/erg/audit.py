"""Intraday control and PD cohort comparison. No individual rows are exported."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import mean
import subprocess
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
V2 = 'a2505269f8f57f5752e854d60dfe295feb2e993e913df4b582200899e196e530'
V1 = '0dfc314cf738c30cc587715bb48a9efa245643fafa9cd41bc18a852bfdb0dc88'
LIMITS = ('1','1.05','1.10','1.15')


def need(ok,label):
    if not ok:
        raise ArithmeticError(label)


def read(path,digest):
    need(sha256(path.read_bytes()).hexdigest()==digest,'Workbook digest')
    with ZipFile(path) as z:
        def xml(name):
            return ET.fromstring(z.read('xl/'+name+'.xml'))
        names = [a.get('name') for a in xml('workbook').findall('.//{*}sheet')]
        strings = [''.join(s.itertext()) for s in xml('sharedStrings').findall('{*}si')]
        def sheet(i,name,columns):
            need(names[i-1]==name+' Data','Sheet name')
            out = {}
            for cell in xml('worksheets/sheet'+str(i)).findall('.//{*}c'):
                addr,v = cell.get('r'),cell.findtext('{*}v')
                if v is not None and addr[0] in columns and addr[1:].isdigit():
                    out[addr] = strings[int(v)] if cell.get('t')=='s' else v
            return out
        return [(sheet(1+i,g+' Demographic','A'+side),
                 sheet(7+i,g+' ERG','ABCDEFGHIJKLMN'),
                 sheet(9+i,g+' OCT','ABCDEFGHIJKLMNOPQRST'),side)
                for i,(g,side) in enumerate([('Ctrl','D'),('PD','F')])]


def keys(t,col='B'):
    first = 1 if t.get('A1')=='Px ID' else 2
    need(t['A'+str(first)]=='Px ID' and t[col+str(first)] in ('Eye Tested','Tested Eye'),'Header')
    out = {}
    for r in sorted({int(k[1:]) for k in t if int(k[1:])>first}):
        i = str(r)
        ident = t['A'+i].replace(' ','')
        side = t[col+i]
        need(re.fullmatch(r'ID[0-9]{3}',ident) and side in ('RE','LE'),'ID and side')
        need(all(code!=ident for code,_ in out),'Repeated person')
        out[ident,side] = i
    return out


def records(book,original):
    new = read(book,V2)
    old = read(original,V1) if original else None
    ids = set()
    cohorts = []
    for j,(demo,erg,octs,side) in enumerate(new):
        d,e,o = keys(demo,side),keys(erg),keys(octs)
        need((len(d),len(e),len(o))==[(21,17,15),(16,15,11)][j], 'Roster')
        need(e.keys() | o.keys() <= d.keys(),'Cohort and side')
        people = {k for k,_ in d}
        need(not (ids & people),'Cohort overlap')
        ids |= people
        if old:
            prior = keys(old[j][0],side)
            need(prior.keys() <= d.keys() and (len(prior),len(e.keys()-prior.keys()))==
                 [(19,1),(16,0)][j], 'Earlier metadata')
            need(old[j][1:3] == (erg,octs),'Release measurements')
        labels = ('before','after') if j==0 else ('pre L-DOPA','post L-DOPA')
        for cols,when in zip(('DFH','JLN'),labels):
            for c,w in zip(cols,('a-wave','b-wave','Flicker')):
                need(erg[c+'1']==w+' amplitude '+when+' (uV)','Amplitude labels')
        for cols,when in zip(('IK','RT'),labels):
            for c,w in zip(cols,('ONL','TRT')):
                need(octs[c+'1']==w+' '+when+' (µm)','Thickness labels')
        complete = set()
        for k,i in o.items():
            missing = ''.join(c for c in 'CDEFGHIJKLMNOPQRST' if c+i not in octs)
            need(missing in ('','LMNOPQRST'),'OCT missingness')
            if not missing:
                need(all(F(octs[c+i])>0 for c in 'IRKT'),'Positive thickness')
                complete.add(k)
        need((len(complete),len(e.keys() & o.keys()),len(e.keys() & complete))==
             [(15,13,13),(10,10,9)][j],'Matched OCT')
        series = []
        for k,i in e.items():
            for s,t in ('CE','IK'):
                need(0 < F(erg[s+i]) < F(erg[t+i]),'a precedes b')
            x = [F(erg[c+i]) for c in 'DFHJLN']
            y = [F(round(10*v),10) for v in x]
            need(max(abs(v-w) for v,w in zip(x,y))<=F(6,10**15),'Tenth precision')
            a,b,f,c,d,g = y
            need(min(-a,b,f,-c,d,g)>0,'Amplitude signs')
            series.append(((-a,b,b+a,f),(-c,d,d+c,g),k in o,k in complete,k[1][0]))
        cohorts.append(series)
    return cohorts


def omit(T):
    for j,arm in enumerate(T):
        for i in range(len(arm)):
            s = T[:]
            s[j] = arm[:i]+arm[i+1:]
            yield s


def contrast(T,fn):
    return mean(fn(row) for row in T[1])-mean(fn(row) for row in T[0])


def residual(T,G,b_only=False):
    # Independent h per eye, shared by flash and flicker. Allow +/- 0.05 on
    # each component at each date before h. Compute the exact endpoint minimum.
    k = 1 if b_only else 2
    d = F('0.10' if b_only else '0.15')
    def term(row,s):
        x,y = (s*(a[k]-a[3]) for a in row[:2])
        return min(h*(y-d)-x-d for h in (1/G,G))
    return sum(mean(term(row,s) for row in arm) for s,arm in zip((-1,1),T))


def pack(T):
    # Sufficient statistics only, in tenths of a microvolt. No codes, sides or rows.
    arms = []
    for sign,arm in zip((-1,1),T):
        sums = [[sum(int(10*r[t][k]) for r in arm) for k in range(4)] for t in (0,1)]
        sq = [sum(int(10*(r[1][k]-r[0][k]))**2 for r in arm) for k in (0,1)]
        abs2 = [sum(abs(sign*int(20*(r[1][k]-r[1][3]))-delta) for r in arm)
                for k,delta in ((2,3),(1,2))]
        arms.append(dict(n=len(arm),sums=sums,sq=sq,abs20=abs2))
    return arms


def test(T):
    a,b = T
    def diff(fn):
        return F(fn(b),b['n'])-F(fn(a),a['n'])
    def mean_gap(t,k):
        return diff(lambda v:v['sums'][t][k])/10
    change = [mean_gap(1,k)-mean_gap(0,k) for k in range(4)]
    need(change[2]==change[1]-change[0],'Shared trough')
    def interaction(k):
        ss = sum(x['sq'][k]-F((x['sums'][1][k]-x['sums'][0][k])**2,x['n']) for x in T)
        return (10*change[k])**2*(a['n']+b['n']-2)/(ss*(F(1,a['n'])+F(1,b['n'])))
    stats = [interaction(k) for k in (0,1)]
    def peak(G,k):
        # For a common gain the signed ratio is monotone. With separate
        # cohort gains check all four endpoints. Interior zeros are retained.
        v0 = mean_gap(0,k)
        def gap(r,v):
            return (v*F(b['sums'][1][k],10*b['n'])-r*F(a['sums'][1][k],10*a['n'])-v0)/(2+r+v)
        ends = (1/G,G)
        def closest(vals):
            return max(F(0),min(vals),-max(vals))
        return [closest([gap(h,h) for h in ends]),closest([gap(r,v) for r in ends for v in ends])]
    def lower(G,k):
        mid,half=(G+1/G)/2,(G-1/G)/2
        d=F('0.15' if k==2 else '0.10')
        spread=sum(F(x['abs20'][int(k==1)],20*x['n']) for x in T)
        return mid*(mean_gap(1,k)-mean_gap(1,3))-(mean_gap(0,k)-mean_gap(0,3))-2*d*(mid+1)-half*spread
    rows = {}
    for label in LIMITS:
        G=F(label)
        rows[label]=peak(G,2)+peak(G,3)+[lower(G,2),lower(G,1)]
    return change,stats,rows


def run(all_rows,node=False,limits=None):
    matched = [[r for r in arm if r[2]] for arm in all_rows]
    complete = [[r for r in arm if r[3]] for arm in all_rows]
    misleading = contrast(matched,lambda r:r[1][2]-r[0][2])
    need(4<misleading<5,'Key-only sensitivity')
    out = {}
    queries,expected = [],[]
    for key,T in (('erg',all_rows),('both',complete)):
        arms=pack(T)
        gaps,stats,results=test(arms)
        for label,answers in results.items():
            need(answers[-2:]==[residual(T,F(label),q) for q in (False,True)],'Row and aggregate agreement')
            if node:
                def decimal(x):
                    t=int(x*10)
                    return f'{t//10}.{t%10}'
                rows = [[arm,arm+str(i),side,*map(decimal,(x[0],x[1],y[0],y[1]))]
                        for arm,series in zip('RV',T) for i,(x,y,_,_,side) in enumerate(series)]
                queries.append(dict(rows=rows,G=label))
                expected.append(answers[:2])
        drops=[contrast(u,lambda r:r[1][2]-r[0][2]) for u in omit(T)]
        minima=[min(residual(u,F(g)) for u in omit(T)) for g in LIMITS]
        # Coarse outward bounds avoid saving precise deletion summaries.
        out[key]=dict(arms=arms,omit_change_hundredths=[int(min(drops)*100//1),-int(-max(drops)*100//1)],
                      omit_floor_thousandths=[int(x*1000//1) for x in minima])
    if node:
        cmd=['node',str(HERE/'calculator.cjs')]+([str(limits)] if limits else [])
        response=json.loads(subprocess.check_output(cmd,input=json.dumps(queries),text=True))
        need(len(response)==len(expected),'Calculator count')
        for row,(a,b) in zip(response,expected):
            need([F(item[0]) for item in row]==[a,b,b,b] and all(item[2] for item in row),'Peak calculator')
        print('PASS 32 live Peak checks with positive adjusted magnitudes')
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--book',type=Path)
    parser.add_argument('--old',type=Path)
    parser.add_argument('--node',action='store_true')
    parser.add_argument('--limits',type=Path)
    args=parser.parse_args()
    saved=json.loads((HERE/'aggregates.json').read_text(encoding='ascii'))
    if args.book:
        need(run(records(args.book,args.old),args.node,args.limits)==saved,'Workbook comparison')
    elif args.old or args.node:
        parser.error('Supply --book with --old or --node')
    for key,n in [('erg',[17,15]),('both',[13,9])]:
        T=saved[key]['arms']
        need([x['n'] for x in T]==n,'Sample sizes')
        change,stats,table=test(T)
        need(round(1000*change[2])==(1170 if key=='erg' else 2202),'Peak difference')
        if key=='erg':
            need([round(100*t) for t in stats]==[27,42],'Published a and b interaction')
        print(key,'a b P flicker changes and F values',*[round(float(x),6) for x in change+stats])
        for label,row in table.items():
            need(min(row[-2:])>0 and (label=='1' or row[1]==row[3]==0),'Common scale test')
            print(label,*[round(float(x),6) for x in row])
    print('PASS aggregate arithmetic. Source linkage and omissions require --book.')


if __name__=='__main__':
    main()
