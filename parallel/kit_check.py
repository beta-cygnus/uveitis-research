"""Offline acceptance of the two-visit handoff, with or without a separate kit.

Run python -B -S parallel/kit_check.py [extracted-kit]. Only the repository's
trusted Python report and independent SQLite replay are executed. The supplied
kit is read as data. Check the form against static controls and output bindings,
compare its embedded and on-disk invented CSVs, and replay both handout paths.
This is not browser automation, PDF inspection, authentication of study keys,
or validation on a real experiment. No file in either package is modified.
"""
from argparse import ArgumentParser
from contextlib import closing
import json
from pathlib import Path
import re
from runpy import run_path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
TABLE = ("roster", "clear_pairs", "clear_rises", "corroborated",
         "also_v_fall", "qualified_on_v", "all_three")
EXPECTED = [[9,6], [6,4], [5,4], [4,3], [3,3], [1,1], [1,1]]
FILES = ("roster", "scores", "views", "erg")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def controls(html, form):
    primary = form.split("Optional separate review")[0]
    require("Compare one scheduled pair" not in primary, "Full-schedule control in compact review")
    for label in ("Lab report", "Local animal CSV files", "Check local files",
                  "Unchanged four-component total", "Did the field become easier to grade?",
                  "Which records could not be compared?", "Was the ERG measured or non-recordable?"):
        require(label in primary and label in html, "Missing shared control or panel: "+label)
    for key in ("source", "before", "after", "ampCode", "minV", "minS", "minE", "runReview"):
        require(re.search(r'<(?:input|select|button)\b[^>]*\bid="'+key+'"',html), "Missing control: "+key)
    for token in ('data-page="cohort">Lab report', 'value="local">Local animal CSV files',
                  'el("runReview").onclick=run', 'WindowReport.report(files,days,endpoint',
                  'v.recorded_rise.yes', 'v.corroboration.yes', 'row("impaired_to_clear"',
                  'drop:"Qualified fall"', 'no_drop:"Below threshold"', 'd.trace_status.map'):
        require(token in html, "Missing display binding: "+token)
    # Every blank eye/animal line on the form must have a corresponding report row.
    visible = re.findall(r'\["([^"]+)",\s*t\.(\w+)\]', html)
    require(tuple(k for _,k in visible)==TABLE, "Changed stable-total output order")
    labels = re.findall(r'^\|\s*([^|\n]+?)\s*\|\s*___\s*\|\s*___\s*\|',primary,re.M)
    require(len(labels)==len(TABLE) and labels[1:]==[s for s,_ in visible[1:]]
            and labels[0] in ("Same unrounded total",visible[0][0]), "Form and displayed rows differ")


def check(kit):
    def read(name):
        return (kit/name).read_text(encoding="utf-8-sig")

    html, guide = read("Validation.html"), read("Review.md")
    controls(html, read("Review-plan.md"))
    require("NONE" in guide and "NONE" in read("Columns.md"), "Missing no-ERG instructions")
    printed = re.findall(r"^\|[^|\n]+\|\s*(\d+)\s*\|\s*(\d+)\s*\|",guide,re.M)
    require([[int(x),int(y)] for x,y in printed]==EXPECTED[:6], "Guide counts changed")
    marker = re.search(r"\bconst\s+project\s*=\s*",html)
    require(marker, "Missing embedded fictional data")
    sample = json.JSONDecoder().raw_decode(html,marker.end())[0]["sample"]
    csvs = {f:read(f"window/fictional/{f}.csv") for f in FILES}
    require(sample==csvs, "Browser sample and fictional CSV files differ")

    # Paths to executable code are independent of the optional kit argument.
    app = run_path(str(ROOT/"window"/"report.py"))
    sql = run_path(str(ROOT/"window"/"independent.py"))
    for name, header in app["SPEC"].items():
        require(read(f"window/blank/{name}.csv").rstrip("\n")==header, "Bad template: "+name)
    require(read("window/blank/erg-with-status.csv").rstrip("\n")==app["SPEC"]["erg"]+",recordability",
            "Bad ERG status template")
    with closing(sql["load_demo"](kit/"window")) as db, TemporaryDirectory() as tmp:
        for name, content in csvs.items():
            (Path(tmp)/(name+".csv")).write_bytes(content.encode("ascii"))
        for endpoint in ("DARK_B", "NONE"):
            omitted = endpoint=="NONE"
            if omitted:
                (Path(tmp)/"erg.csv").unlink()
                db.execute("DELETE FROM erg")
            data = app["report"](tmp,["7","14"],endpoint,1,1,20)
            require(data==sql["replay"](db,1,1,20), "SQL disagreement: "+endpoint)
            rows = [data["fundus"]["stable"][key] for key in TABLE]
            expected = EXPECTED[:5]+[[0,0],[0,0]] if omitted else EXPECTED
            require(data["roster"]==[16,8] and rows==expected, "Nested counts: "+endpoint)
            v = data["vitreous"]["fall"]
            require([v["roster"][0],v["recorded_rise"]["yes"][0],v["corroboration"]["yes"][0]]
                    ==[9,7,4], "All-directions comparison changed")
            if omitted:
                require(data["absent_rows"]["erg"]==32 and v["recording_on_corroborated"]["missing"]==[4,4]
                        and not any(n for day in data["trace_status"] for q in day.values() for n in q.values()),
                        "No-file case must show 16 missing rows on each date and 0 of 4 comparable pairs")
    print("PASS kit controls, form, embedded sample and full SQL agreement with and without ERG")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("kit",nargs="?",type=Path,default=ROOT)
    check(parser.parse_args().kit.resolve())
