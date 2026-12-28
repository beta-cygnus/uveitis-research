"""Extend the existing L graph with the mouse checks and certify unit-step schedules."""
import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path
import sys
import json
from hashlib import sha256
from statistics import median
from itertools import permutations
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", NS[1:-1])
MIDDLE = ("W2", "W3", "W4", "W5")
PREREQS = {"W1": {"L12"}, **{k: {"W1"} for k in MIDDLE},
           "W6": set(MIDDLE), "W7": {"W6"}}


def check(value, msg):
    if not value:
        raise ValueError(msg)


def certify(root, tasks, graph, solver):
    """L12 must finish first. W takes 3 sequential steps plus 4 independent tasks."""
    check({k for k in tasks if k.startswith("W")} == PREREQS.keys(), "Mouse task set changed")
    for k, deps in PREREQS.items():
        row = tasks[k]
        check(Counter(row["requires"].split()) == Counter(deps), "Mouse dependencies changed")
        check(row["status"] in {"done", "active", "planned"}, "Unknown status")
        if row["status"] != "planned":
            check(all(tasks[d]["status"] == "done" for d in deps), "Unfinished prerequisite")
    parents, tail = solver.graph(root / "tasks.csv")
    check(set(parents) == graph.LEADS and max(tail.values()) == 5, "Review L graph")
    result = []
    for p in range(1, 5):
        l = solver.schedule(parents, tail, p)
        w = [["W1"]] + [list(MIDDLE[i:i+p]) for i in range(0,4,p)] + [["W6"], ["W7"]]
        waves = l + w
        pos = {key:i for i, group in enumerate(waves) for key in group}
        check(sum(map(len,waves)) == len(pos) == 23 and set(pos) == graph.LEADS | set(PREREQS),
              "Missing or repeated task")
        check(all(0 < len(g) <= p for g in waves), "Worker capacity exceeded")
        check(all(pos[d] < pos[t] for t in pos for d in tasks[t]["requires"].split() if d != "Z8"),
              "Dependency violation")
        check(len(l) == max(5, 1+(15+p-1)//p) and len(w) == 3+(4+p-1)//p, "Missed lower bound")
        result.append((p,len(l),len(w),len(waves)))
    check([r[-1] for r in result] == [23,14,11,9], "Combined bound changed")
    return result


def draw(root):
    sys.path.insert(0, str((root / "parallel").resolve()))
    import lead_graph as graph
    import lead_schedule as solver
    tasks = graph.ledger(root)
    steps = certify(root, tasks, graph, solver)
    svg = ET.fromstring(graph.draw(root))
    tracked = graph.LEADS | set(PREREQS)
    counts = Counter(tasks[k]["status"] for k in tracked)
    latest = max(datetime.fromisoformat(tasks[k]["last_status_recorded_utc"]) for k in tracked)
    summary = (f"{counts['done']} of 23 complete     /     {counts['active']} active     /     "
               f"{counts['planned']} planned")

    # Preserve the original evidence questions and measured L15 trial in one translated band.
    children = list(svg)
    start = next(i for i,t in enumerate(children) if t.get("id")=="L12") + 1
    footer = children[start:]
    check(svg.get("height")=="1120" and footer[0].get("y")=="734", "Review lead layout")
    for child in footer:
        svg.remove(child)
    extra = 553
    height = str(1120 + extra + 170)
    svg.set("height", height)
    svg.set("viewBox", "0 0 1540 " + height)
    svg.find(NS+"rect").set("height", height)
    svg.find(NS+"title").text = "Bristol uveitis research checks and mouse controls"
    svg.find(NS+"desc").text = (
        f"{summary}. Arrows lead from prerequisites to dependents. "
        "The previous release Z8 enables the 16 L tasks. After L12, W1 opens four parallel "
        "checks W2 to W5. W6 requires all four and precedes W7. "
        "Equal-step minima with one through four workers are 23, 14, 11 and 9. "
        "Three evidence questions remain open. The separate L15 and W7 timing forecasts missed their targets.")
    for t in svg.findall(NS+"text"):
        if t.get("y") == "39" and t.get("x") == "1494":
            t.text = latest.strftime("%Y-%m-%d   %H:%M UTC")
        if t.get("y") == "87":
            t.text = "External evidence, ERG profiles and mouse controls"
        if t.get("y") == "125" and t.get("x") == "46":
            t.text = summary
    prior = svg.find(f"{NS}g[@id='Z8']")
    prior.findall(NS+"text")[-1].text = "Starting point outside the 23 tasks"

    def add(parent, tag, **attrs):
        return ET.SubElement(parent, NS+tag, {k.replace("_","-"):str(v) for k,v in attrs.items()})

    def label(parent, x, y, value, size, color, bold=False, anchor="start", spacing=0):
        add(parent, "text", x=x, y=y, fill=color, font_size=size, text_anchor=anchor,
            font_weight=700 if bold else 400, letter_spacing=spacing).text = value

    def box(parent, x, y, width, height, fill, stroke="none"):
        add(parent, "rect", x=x, y=y, width=width, height=height, rx=10, fill=fill,
            stroke=stroke, stroke_width=1.4)

    def edge(src, dst, x, top, bottom):
        group = add(svg, "g", data_from=src, data_to=dst)
        add(group, "path", d=f"M{x} {top} V{bottom-3}", fill="none", stroke="#547486",
            stroke_width=2.3, marker_end="url(#tip)")

    def node(key, x, y, headline, note, wide=False):
        row = tasks[key]
        status = row["status"]
        fill, stroke, color = graph.PALETTE[status]
        group = add(svg, "g", id=key, data_status=status, data_requires=row["requires"])
        add(group, "title").text = (row["title"] + " · " + row["exit_condition"]
                                     + " Requires " + row["requires"])
        tag = key + "  /  " + status.upper()
        if wide:
            box(group, x,y,1448,58,fill,stroke)
            label(group,x+19,y+35,tag,16,color,True,spacing=0.7)
            label(group,x+202,y+36,headline,22,graph.INK,True)
            label(group,x+1428,y+35,note,18,graph.MUTED,anchor="end")
        else:
            box(group,x,y,344,85,fill,stroke)
            label(group,x+172,y+22,tag,14,color,True,"middle",0.5)
            label(group,x+172,y+47,headline,20,graph.INK,True,"middle")
            label(group,x+172,y+70,note,17,graph.MUTED,anchor="middle")

    edge("L12","W1",770,685,715)
    node("W1",46,715,"Set the mouse control test","Fix the two strength ranges and error limits",True)
    middle = [("Recover profiles","Check paired eye records"),
              ("Check the endpoint","Verify b-wave definitions"),
              ("Solve independently","Test input order and ties"),
              ("Run the model","Compare the two strength ranges")]
    for i,(key,(headline,note)) in enumerate(zip(MIDDLE,middle,strict=True)):
        x = 46+368*i
        edge("W1",key,x+172,773,803)
        edge(key,"W6",x+172,888,918)
        node(key,x,803,headline,note)
    node("W6",46,918,"Compare recorded and simulated peaks","Check which changes went undetected",True)
    edge("W6","W7",770,976,1006)
    node("W7",46,1006,"Verify the mouse results and publish","Reproduce from a clean copy and update the decision",True)

    card = add(svg, "g", id="schedule")
    box(card,46,1089,1448,156,"#f0f5f7")
    label(card,68,1121,"23 TASKS    /    EQUAL-DURATION MODEL",16,graph.TEAL,True,spacing=1.1)
    label(card,68,1158,"Four workers reach the nine-step minimum",25,graph.INK,True)
    label(card,68,1190,"L12 separates the two stages. Tasks have equal duration and no handoff cost.",
          17,graph.MUTED)
    label(card,68,1217,"These are scheduling bounds. The measured Python trial appears below.",17,graph.MUTED)
    add(card,"line",x1=745,y1=1108,x2=745,y2=1226,stroke="#c6d6dc",stroke_width=1.5)
    for j,note in enumerate(("Workers","L steps","W steps","Total steps")):
        label(card,774,1122+33*j,note,18,graph.INK if j==3 else graph.MUTED,j==3)
    for p,l,w,total in steps:
        x = 984+134*(p-1)
        if p == 4:
            box(card,x-56,1101,112,132,"#d7ede7")
        for j,num in enumerate((p,l,w,total)):
            label(card,x,1122+33*j,str(num),21 if j==3 else 18,
                  graph.TEAL if p==4 else graph.INK,j in (0,3),"middle")

    add(svg,"g",transform=f"translate(0 {extra})").extend(footer)
    wlog = json.loads((root/"validation/profiles/mouse/times.json").read_text(encoding="utf8"))
    pin = wlog.pop("digest")
    check(sha256(json.dumps(wlog,sort_keys=True,separators=(",",":")).encode()).hexdigest()==pin,
          "Check the mouse timing log")
    runs = wlog["runs"]
    check([r["workers"] for r in runs]==[n for order in permutations((1,2,4)) for n in order] and
          len({r["result_sha256"] for r in runs})==1, "Unexpected mouse trial")
    a,b,c = [median(r["elapsed_ns"] for r in runs if r["workers"]==n)/1e6 for n in (1,2,4)]
    serial = 2*b/a-1
    predicted = a*(serial+(1-serial)/4)
    miss = (predicted-c)/c
    wins = sum(min(runs[j:j+3],key=lambda r:r["elapsed_ns"])["workers"]==1 for j in range(0,18,3))
    check(wins==6 and a<c<b and serial>1 and miss>0.1,"Review the mouse timing interpretation")
    bottom=add(svg,"g",id="mouse-trial")
    box(bottom,46,1663,1448,147,"#e3f4ef")
    label(bottom,68,1695,"W7    /    REBUILD THE 800 MOUSE TABLE ROWS",16,graph.TEAL,True,spacing=1.1)
    label(bottom,68,1736,"One worker won all six rounds",24,graph.INK,True)
    label(bottom,68,1774,f"Median times for 1, 2 and 4 workers     {a:.1f}  /  {b:.1f}  /  {c:.1f} ms",19,graph.MUTED)
    add(bottom,"line",x1=730,y1=1686,x2=730,y2=1786,stroke="#a7cfc5",stroke_width=1.5)
    label(bottom,766,1709,f"Four workers took {c/a:.2f}× as long as one",23,graph.INK,True)
    label(bottom,766,1747,f"The Amdahl fit gave f = {serial:.3f} and predicted {predicted:.1f} ms, {miss:.1%} too high.",18,graph.MUTED)
    label(bottom,766,1778,"The offline page reads saved counts. It never starts a worker pool.",18,graph.MUTED)
    output = ET.tostring(svg,encoding="unicode") + "\n"
    parsed = ET.fromstring(output)
    nodes = [g.get("id") for g in parsed.findall(".//*[@data-status]")]
    edges = [(g.get("data-from"),g.get("data-to")) for g in parsed.findall(".//*[@data-from]")]
    expected = [(p,k) for k in tracked for p in tasks[k]["requires"].split()]
    check(Counter(nodes) == Counter(tracked | graph.QUESTIONS | {"Z8"}), "Node coverage")
    check(len(edges) == 37 and Counter(edges)==Counter(expected), "Arrow coverage")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--svg", type=Path, help="Override Mouse.svg at the repository root")
    parser.add_argument("--write", action="store_true", help="Generate instead of checking")
    args = parser.parse_args()
    target = args.svg or args.root / "Mouse.svg"
    result = draw(args.root)
    if args.write:
        target.write_text(result, encoding="utf-8", newline="\n")
    check(target.read_text(encoding="utf-8") == result, "Mouse.svg is stale. Run with --write.")
    print("PASS Mouse.svg, 23 tasks, 37 prerequisites, 3 questions, L15 trial, minima 23/14/11/9.")


if __name__ == "__main__":
    main()
