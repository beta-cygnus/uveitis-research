"""Build Mouse.html offline from exact aggregate counts and the static template."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from curve import curves

HERE=Path(__file__).resolve().parent
PAGE=HERE.parents[2]/"Mouse.html"


def page():
    template=(HERE/"demo.html").read_text(encoding="utf8")
    view=(HERE/"demo.js").read_text(encoding="utf8").strip()
    if view.count("/* COUNTS */")!=1 or "</script" in view.lower():
        raise ValueError("Check view script")
    if template.count("/* VIEW */")!=1 or template.count("@@HASH@@")!=1:
        raise ValueError("Check placeholders")
    body=view.replace("/* COUNTS */",json.dumps(curves(),separators=(",",":")))
    pin=b64encode(sha256(("\n"+body+"\n").encode("utf8")).digest()).decode("ascii")
    return template.replace("/* VIEW */",body).replace("@@HASH@@","'sha256-"+pin+"'")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    data=page()
    if args.write:
        PAGE.write_text(data,encoding="utf8",newline="\n")
    if data!=PAGE.read_text(encoding="utf8"):
        raise ValueError("Mouse.html differs from the checked calculations")
    print("PASS standalone Mouse.html matches its template, script and exact numerical data.")
