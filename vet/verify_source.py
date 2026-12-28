"""Optional local PDF check. No downloads or output files."""
import argparse
from fractions import Fraction as Q
import hashlib
from pathlib import Path
import re
import pypdfium2
from vet import load

SHA="c8a65f83e29b23e6ea966240b9a35e3cd98cb8bf04ea7c327b69f76c47181bdc"
HORSES=("I","II","III","IV","V","VI","VII")


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Unexpected dissertation file.")
    doc=pypdfium2.PdfDocument(path)
    def page(n):
        return doc[n-1].get_textpage().get_text_range().replace("\r","").replace("\ufffe","")
    def table(t,p):
        raw=page(p).split(f"Tabelle {t}:",1)[1]
        rows=re.findall(r"(?m)^ *(0|5|10|1|2|3) +(\d+(?:[.,]\d+)?) +(\d+(?:[.,]\d+)?) *$",raw)[:3]
        if [x[0] for x in rows]!=(["0","5","10"] if t<54 else ["1","2","3"]):
            raise ValueError(f"Unexpected rows in table {t}.")
        return [tuple(Q(v.replace(",",".")) for v in x[1:]) for x in rows]
    ratios,profiles={},{}
    for i,(name,p,q) in enumerate(zip(HORSES,(96,99,101,104,107,109,111),(98,100,102,106,108,110,112))):
        a=table(13+4*i,p)
        b=table(15+4*i,q)
        ratios[name]=[x[j]/y[j] for j in (0,1) for x,y in zip(b,a)]
        lag=table(14+4*i,97 if i==0 else 104 if i==3 else q)
        for h,(pulses,delays) in enumerate(zip(b,lag),1):
            profiles[name,h]=pulses+delays
    follow=[a+b for a,b in zip(table(54,120),table(55,120))]
    same=[k for k,v in profiles.items() if v==follow[-1]]
    for n,term in ((98,"hebung der Netzhaut"),(108,"Netzhautfalte"),(214,"Netzhautablösung")):
        if term not in page(n):
            raise ValueError("Narrative reference absent.")
    return ratios,follow,same


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf",type=Path)
    ratios,follow,same=extract(ap.parse_args().pdf)
    saved=load()
    if ratios!={k:row[0]+row[1] for k,row in saved.items()} or same!=[("I",1)]:
        raise SystemExit("Check ratios or repeated-profile match.")
    if [v[1] for v in follow]!=list(map(Q,("23.8","30.7","36.1"))):
        raise SystemExit("Repeated profile failed.")
    print("PASS. Source hash, 42 ratios, 21 affected-eye profiles and one profile match.")
    print("Check qualitative findings, timing and selection manually.")
