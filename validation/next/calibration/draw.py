"""Generate the public recording-test dependency diagram. No external packages."""
from argparse import ArgumentParser
from collections import Counter
from html import escape
import csv
import json
from statistics import median
from xml.etree import ElementTree
from schedule import graph, ROOT, K
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = ROOT/"Calibration.svg"


def render():
    tasks,deps = graph()
    with (HERE/"times.csv").open(encoding="ascii",newline="") as f:
        timings = list(csv.DictReader(f))
    def speed(kind):
        def duration(p):
            return median(int(r["elapsed_ns"]) for r in timings if
                          r["condition"]==kind and int(r["workers"])==p)
        return duration(1)/duration(4)
    ideal = json.loads((HERE/"forecast.json").read_text(encoding="ascii"))["ideal"][-1]
    count = Counter(tasks[k]["status"] for k in K)
    latest = max(tasks[k]["last_status_recorded_utc"] for k in K)[:16]
    ink = "#102f44"
    soft = "#425f70"
    teal = "#066756"
    blue = "#1c5598"
    amber = "#8d4712"
    doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1050" '
           'viewBox="0 0 1600 1050" role="img" aria-labelledby="title desc">',
           '<title id="title">Bristol research task graph and measured parallel performance</title>',
           '<desc id="desc">After the earlier 20 tasks the recording study branches into measurement, '
           'assignment search, evidence and independent checking. The search leads to schedule verification. '
           'Interpretation and schedule checks precede release. Three outside evidence requirements remain open.</desc>',
           '<defs><marker id="tip" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="12" '
           'refX="10" refY="6" orient="auto"><path d="M0,0 L11,6 L0,12 Z" fill="#628893"/></marker></defs>',
           '<rect width="1600" height="1050" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,s,size=21,color=ink,bold=False,align="start"):
        doc.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(s)}</text>')
    def rect(x,y,w,h,bg,stroke="none",r=10):
        doc.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{bg}" '
                   f'stroke="{stroke}" stroke-width="1.5"/>')
    def rule(y):
        doc.append(f'<path d="M48 {y}H1552" fill="none" stroke="#c7d8df" stroke-width="2"/>')
    label(48,46,"BRISTOL    /    PRECLINICAL UVEITIS     •     RECORDING STUDY",19,teal,True)
    label(1552,46,latest+" UTC",19,soft,False,"end")
    label(48,103,"Can recording changes explain both ERG waves?",43,ink,True)
    label(48,145,"20 archive tasks complete    /    "+str(count["done"])+" of 9 follow-up tasks complete",23,soft)
    label(1552,145,"4 agent slots     •     3 evidence gaps",22,soft,True,"end")
    rule(169)
    points = {
        "N14":(48,236,"Archive kit","20 prior tasks"),
        "K01":(48,402,"Recording model","Define the limits"),
        "K04":(363,236,"Matched data","11 paired right eyes"),
        "K02":(363,348,"Single visits","Find offset limits"),
        "K05":(363,456,"Independent check","Verify fitted values"),
        "K03":(363,568,"Joint search","5,376 settings"),
        "K06":(678,402,"Link the visits","Test one eye roster"),
        "K08":(678,568,"Parallel speed","Time 1–4 workers"),
        "K07":(993,324,"Lab decision","Check what matters"),
        "K09":(1308,448,"Public release","Replay and verify")
    }
    def arrow(a,b,d):
        assert a in deps[b]
        doc.append(f'<g data-from="{a}" data-to="{b}"><path d="{d}" fill="none" '
                   'stroke="#628893" stroke-width="2.6" marker-end="url(#tip)"/></g>')
    arrow("N14","K01","M170 282 V352")
    for i,k in enumerate(("K04","K02","K05","K03")):
        y = 375+18*i
        z = points[k][1]
        arrow("K01",k,f"M292 {y} C329 {y} 319 {z} 359 {z}")
    for a,b,start,end in [
        ("K02","K06",348,378),("K05","K06",456,402),("K03","K06",546,426),
        ("K03","K08",568,568),("K06","K07",402,342),("K07","K09",324,428)]:
        x = points[a][0]+244
        arrow(a,b,f"M{x} {start} C{x+34} {start} {x+32} {end} {x+67} {end}")
    arrow("K04","K07","M607 236 H925 C958 236 947 303 989 303")
    arrow("K08","K09","M922 568 H1238 C1270 568 1267 470 1304 470")
    style = {"done":("#e9f6f1","#9acdbd",teal,"DONE"),
             "active":("#edf4ff","#92b4dd",blue,"ACTIVE"),
             "planned":("#f5f7f9","#c3d1db",soft,"NEXT")}
    for key,(x,y,title,line) in points.items():
        state = tasks[key]["status"]
        fill,edge,fg,name = style[state]
        doc.append(f'<g data-task="{key}" data-status="{state}">')
        rect(x,y-46,244,92,fill,edge)
        label(x+15,y-22,key+"   /   "+name,16,fg,True)
        label(x+15,y+6,title,22,ink,True)
        label(x+15,y+31,line,19,soft)
        doc.append("</g>")
    rule(644)
    label(48,692,"Modeled schedule",28,ink,True)
    label(48,727,"29 tasks   •   46 dependencies   •   equal durations",21,soft)
    for i,(n,stages) in enumerate(((1,29),(2,17),(3,14),(4,12))):
        y = 764+i*37
        label(48,y,f"{n} worker"+("s" if n>1 else ""),19,ink,n==4)
        rect(168,y-15,15*stages,16,teal if n==4 else "#b0c8d0",r=3)
        label(181+15*stages,y,f"{stages} stages",18,ink,n==4)
    doc.append('<path d="M777 678 V885" stroke="#c7d8df" stroke-width="2"/>')
    label(824,692,"Measured grid replay",28,ink,True)
    label(824,727,"Four workers versus one   •   32 timed runs",21,soft)
    for i,(s,v,color) in enumerate((("Fresh pool",speed("fresh"),blue),("Reused pool",speed("reused"),teal),
                                    ("Amdahl ideal",ideal,"#738b98"))):
        y = 772+45*i
        label(824,y,s,20,ink,i==1)
        rect(986,y-18,round(v*114,2),20,color,r=3)
        label(1459,y,f"{v:.2f}×",22,ink,True)
    rect(48,915,1504,102,"#fff4e7",r=12)
    label(70,951,"STILL OPEN    /    EXTERNAL VALIDATION",18,amber,True)
    for x,s in [(70,"01    Linked inflammation and injury"),(600,"02    Masked visibility grades"),
                (1060,"03    Quality-checked repeat ERG")]:
        label(x,990,s,22,ink,True)
    doc.extend(["</g>","</svg>"])
    result = "\n".join(doc)+"\n"
    svg = ElementTree.fromstring(result)
    assert len(svg.findall(".//*[@data-from]"))==13
    arcs = {(e.get("data-from"),e.get("data-to")) for e in svg.findall(".//*[@data-from]")}
    assert arcs=={(a,b) for b in K for a in deps[b]}
    return result


if __name__=="__main__":
    ap = ArgumentParser()
    ap.add_argument("--write",action="store_true")
    svg = render()
    if ap.parse_args().write:
        FILE.write_text(svg,encoding="utf8",newline="\n")
    assert FILE.read_text(encoding="utf8")==svg
    print("PASS graph matches 9 tasks and 13 arrows including the archive dependency")
