"""Build or verify the self-contained, two-visit signed-peak worksheet."""
import re
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
LIMITS=HERE.parent
ROOT=LIMITS.parents[2]
sys.path.insert(0,str(LIMITS/'third'))
import peak_fit
import sides

HEADER='group,animal,eye,a0,b0,a1,b1'


def demo():
    """Reuse the chart construction. The eye-slot assignment is invented."""
    pairs=sides.recorded()
    changes=peak_fit.chart(peak_fit.load(ROOT)[0],peak_fit.initial(pairs))[0][8]
    def fmt(x):
        n=round(x*10**6)
        if n<=0:
            raise ValueError("Nonpositive amplitude")
        return f'{n//10**6}.{n%10**6:06d}'
    out=[HEADER]
    for arm,ranks in peak_fit.ranks.items():
        for i,rank in enumerate(ranks):
            for j,(a,b) in enumerate(pairs['Mdx',rank]):
                idx=2*i+j
                fields=[arm,arm+str(i+1),"LR"[j],fmt(a),fmt(b),
                        fmt(a+changes[arm,'a'][idx]),fmt(b+changes[arm,'b'][idx])]
                out.append(','.join(fields))
    return '\n'.join(out)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    sample=demo()
    page=(HERE/'page.html').read_text(encoding='utf8')
    for key,file in [('CORE',LIMITS/'core.js'),('PROFILES',LIMITS/'profiles.js'),
                     ('THRESHOLD',HERE/'threshold.js'),('PAGE',HERE/'page.js')]:
        name='/* '+key+' */'
        if page.count(name)!=1:
            raise ValueError(name)
        page=page.replace(name,file.read_text(encoding='utf8').strip())
    if page.count('/* EXAMPLE */')!=1:
        raise ValueError('Expected one simulated example')
    page=page.replace('/* EXAMPLE */',json.dumps(sample))
    tables=re.findall(r'```csv\n([^`]+)\n```',(LIMITS/'Example.md').read_text(encoding='utf8'))
    if len(tables)!=2 or page.count('/* PAIRS */')!=1:
        raise ValueError("Expected two fictional rosters")
    page=page.replace('/* PAIRS */',json.dumps(tables))
    for file,body in ((ROOT/'Peak.html',page),(HERE/'illustration.csv',sample+'\n')):
        if args.write:
            file.write_text(body,encoding='utf8',newline='\n')
        if file.read_text(encoding='utf8')!=body:
            raise ValueError('Rebuild '+file.name)
    print('PASS standalone Peak,',len(page.encode()),'bytes and 20 synthetic eyes')


if __name__=='__main__':
    main()
