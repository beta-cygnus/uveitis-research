"""Rebuild the project graph and check the unit-time scheduling certificate."""
from pathlib import Path
from html import escape
from itertools import combinations
import csv
import argparse
import math
import re

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "Retrospective.svg"
NAMES = {
    1: "Define question", 2: "Supplement", 3: "Graded series",
    4: "Paired ERGs", 5: "Cage allocation", 6: "Figure check",
    7: "Missing views", 8: "Eye linkage", 9: "Dark vs light",
    10: "Find archives", 11: "Evidence", 12: "Animal signals",
    13: "Mouse influence", 14: "Local review", 15: "Replay tests",
    16: "Bristol decision", 17: "Verify release",
}
# Unpinned workers. RA01 and RA17 are the only guaranteed solo tasks.
SLOTS = {
    1: [(k,) for k in NAMES],
    2: [(1,), (2,5), (3,4), (6,9), (7,8), (10,13), (12,14), (11,), (15,16), (17,)],
    3: [(1,), (2,3,5), (4,6,7), (8,9,10), (11,13), (12,14), (15,16), (17,)],
    4: [(1,), (2,3,4,5), (6,7,8,9), (10,14,12,13), (11,), (15,16), (17,)],
}
PREREQ = {1:(),2:(1,),3:(1,),4:(1,),5:(1,),6:(2,),7:(3,),8:(4,),9:(5,),
          10:(6,),11:(7,8,10),12:(5,),13:(9,),14:(5,7,8),15:(11,12,13,14),
          16:(11,12,13,14),17:(15,16)}
STATES = {"done": ("#e3f4ed", "#126951", "Done"), "active": ("#e4f0fe", "#214e8b", "Active"),
          "planned": ("#f2f4f7", "#4e5b68", "Planned")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tasks():
    with (ROOT / "tasks.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    seen = {}
    for r in rows:
        key = r["id"]
        require(key not in seen and all(s in seen for s in r["requires"].split()), key)
        if r["status"] in ("done", "active"):
            require(all(seen[s]["status"] == "done" for s in r["requires"].split()), key)
        if r["status"] == "done":
            require((ROOT / r["artifact"]).is_file(), r["artifact"])
        seen[key] = r
    require({q for q in seen if seen[q]["status"] == "external"} == {"Q1","Q2","Q3"}, "Open tests")
    data = {int(k[2:]): r for k, r in seen.items() if re.fullmatch(r"RA\d\d", k)}
    require(data.keys() == NAMES.keys() and data[1]["requires"] == "U12", "Stage boundary")
    for k, r in data.items():
        if k != 1:
            require(r["requires"].split() == [f"RA{i:02}" for i in PREREQ[k]], r["id"])
        require(r["status"] in STATES, "State")
    return data


def proof():
    ancestors, paths = {}, {}
    for k, deps in PREREQ.items():
        ancestors[k] = set(deps).union(*(ancestors[d] for d in deps))
        paths[k] = [p + (k,) for d in deps for p in paths[d]] or [(k,)]
    length = max(map(len, paths[17]))
    critical = [p for p in paths[17] if len(p) == length]
    require(critical == [(1,2,6,10,11,i,17) for i in (15,16)], "Critical paths")
    require(sum(map(len, PREREQ.values())) == 27, "Edges")
    independent = (6,7,8,9,12)
    chains = ((1,2,6,10,11,15,17), (3,7,14,16), (4,8), (5,9,13), (12,))
    require(sorted(k for c in chains for k in c) == list(NAMES), "Cover")
    require(all(a in ancestors[b] for c in chains for a,b in combinations(c, 2)), "Chain")
    require(all(a not in ancestors[b] for a,b in combinations(independent, 2)), "Width")
    require(ancestors[15] == ancestors[16] == set(range(1,15)), "Join")
    for p, schedule in SLOTS.items():
        done = set()
        for slot in schedule:
            require(0 < len(slot) <= p and len(set(slot)) == len(slot), "Capacity")
            for job in slot:
                require(job not in done and set(PREREQ[job]) <= done, f"Precedence {job}")
            done.update(slot)
        lower = max(length, 2 + math.ceil(13/p) + math.ceil(2/p))
        require(done == set(NAMES) and len(schedule) == lower, "Attainability")
        print(p, "workers", lower, "slots", round(17/lower, 4), "x")
    print("PASS 17 tasks, 27 edges, width 5, span 7, 2 critical paths")

def draw(data):
    count = sum(r["status"] == "done" for r in data.values())
    ink, text, gray, blue = "#103448", "#334f61", "#678894", "#2261b3"
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1640" height="860" viewBox="0 0 1640 860" role="img" aria-labelledby="title desc">',
         '<title id="title">Bristol retrospective comparison task graph</title>',
         '<desc id="desc">Seven slots in an ideal four-worker schedule. Critical tasks are 01, 02, 06, 10, 11, 15 or 16, and 17. Both 15 and 16 depend on all of 11 to 14. Independent validation remains open.</desc>',
         '<style>text{font-family:"Segoe UI",Arial,sans-serif} .node{font-size:19px;font-weight:600}</style>',
         '<rect width="1640" height="860" fill="#f8fbfb"/>',
         '<rect width="1640" height="124" fill="#103448"/>']
    add = s.append

    def label(x,y,txt,fs=18,fill=ink,weight=400,anchor="start"):
        add(f'<text x="{x}" y="{y}" fill="{fill}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}">{escape(txt)}</text>')

    def rect(x,y,w,h,color,radius=12,stroke="none",thick=1):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}" stroke="{stroke}" stroke-width="{thick}"/>')

    def edge(d,primary=False,arrow=True):
        end = f' marker-end="url(#{"b" if primary else "a"})"' if arrow else ""
        add(f'<path d="{d}" fill="none" stroke="{blue if primary else gray}" stroke-width="{3.7 if primary else 2.2}" stroke-linejoin="round" stroke-linecap="round"{end}/>')

    label(40,36,"BRISTOL    /    RETROSPECTIVE RESEARCH     •     30 DEC 2026",16,"#96e3d4",650)
    label(38,86,"How the same-eye review fits together",39,"#ffffff",600)
    label(1598,50,f"{count} / 17 tasks complete",25,"#ffffff",600,"end")
    label(1598,87,"0 / 3 external requirements met",21,"#ffcc9a",600,"end")
    add('<defs>')
    for key, color in [("a",gray), ("b",blue)]:
        add(f'<marker id="{key}" orient="auto" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="9" refY="5"><path d="M0 0L10 5L0 10Z" fill="{color}"/></marker>')
    add('</defs>')
    x = [38,252,466,726,940,1200,1420]
    # Positions follow the four-worker schedule. A filled junction carries all incoming links.
    w = 182
    y = [[386], [210,328,446,564], [210,328,446,564],
         [210,350,478,590], [210], [210,455], [332]]
    centers = {}
    for col, slot in enumerate(SLOTS[4]):
        label(x[col]+w/2,155,f"SLOT  {col+1}",15,"#496675",650,"middle")
        for row, k in enumerate(slot):
            centers[k] = x[col],y[col][row]
    for k in [2,3,4,5]:
        dest = centers[k][1]
        edge(f"M220 386 H236 V{dest} H249",k==2)
    # Redraw the primary spine above the other edges.
    edge("M220 386 H236 V210 H249", True)
    for k in [2,3,4,5]:
        h = centers[k][1]
        edge(f"M434 {h} H463",k==2)
    edge("M648 210 H723", True)
    edge("M908 210 H937", True)
    edge("M648 328 H675 V375",False,False)
    edge("M648 446 H675 V375",False,False)
    edge("M675 375 H700 V350 H723")
    edge("M675 375 V272 H920 V229 H937")
    edge("M434 564 H450 V508 H698",False,False)
    edge("M698 508 V478 H723")
    edge("M698 508 V396 H817 V390")
    edge("M648 564 H684 V590 H723")
    # All four predecessors join before the two independent handoff tasks.
    edge("M908 350 H1154",False,False)
    edge("M908 478 H996 V350",False,False)
    edge("M908 590 H1082 V350",False,False)
    edge("M1122 210 H1154 V350",True,False)
    edge("M1154 210 H1197",True)
    edge("M1154 350 V455 H1197",True)
    edge("M1382 210 H1400 V332 H1417",True)
    edge("M1382 455 H1400 V332 H1417",True)
    for cx, cy, color in ((675,375,gray),(698,508,gray),(996,350,gray),(1082,350,gray),(1154,350,blue),(1154,210,blue)):
        add(f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{color}"/>')
    label(1031,333,"All four required",16,text,600,"middle")
    for k,(left,middle) in centers.items():
        r = data[k]
        color,detail,word = STATES[r["status"]]
        critical = k in (1,2,6,10,11,15,16,17)
        add(f'<g data-task="RA{k:02}"><title>{escape(r["title"])}. Inputs {r["requires"]}.</title>')
        rect(left,middle-37,w,74,color,10,blue if critical else "#94bcb4",2.6 if critical else 1.5)
        label(left+13,middle-9,r["id"],15,detail,700)
        label(left+w-13,middle-9,word,15,detail,600,"end")
        label(left+13,middle+18,NAMES[k],18,ink,650)
        add("</g>")
    rect(1200,521,402,105,"#e9f0fa",10)
    label(1219,550,"Blue marks both critical paths",18,blue,650)
    label(1219,577,"Each takes seven equal-time slots.",17,text)
    label(1219,601,"All incoming links must be satisfied.",17,text)
    rect(38,650,1564,50,"#e8f0f2",8)
    label(55,683,"4 workers reach the ideal seven-slot limit",20,ink,650)
    label(1584,682,"17 tasks   /   27 dependencies   /   2.43× schedule ceiling   /   actual durations vary",18,text,500,"end")
    label(40,739,"External evidence still needed in the same eyes",23,ink,650)
    labels=[("Q1","Independent inflammation and injury grades"),
            ("Q2","Masked visibility of matching retinal fields"),
            ("Q3","Repeated absolute ERGs with trace checks")]
    for i,(k,name) in enumerate(labels):
        left = 38 + i*528
        rect(left,756,508,69,"#fff2df",10)
        label(left+16,798,k,20,"#90491c",700)
        label(left+65,797,name,18,"#694226",550)
    add("</svg>")
    return "\n".join(s)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true")
    modes.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = tasks()
    proof()
    contents = draw(rows).encode("utf8")
    if args.write:
        TARGET.write_bytes(contents)
    elif args.check:
        require(TARGET.read_bytes() == contents, "Regenerate Retrospective.svg from the register")
