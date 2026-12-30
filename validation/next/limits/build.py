"""Build or verify the offline paired ERG worksheet. No remote assets."""
from pathlib import Path
import sys
from examples import examples

here=Path(__file__).resolve().parent
text=(here/"screen.html").read_text(encoding="utf8")
for key in ("core","profiles","ui","eyes","four"):
    tag="/* "+key.upper()+" */"
    if text.count(tag)!=1:
        raise ValueError("Unexpected placeholder")
    text=text.replace(tag,(here/(key+".js")).read_text(encoding="utf8").strip())
if text.count('/* PRESETS */')!=1:
    raise ValueError("Missing synthetic eye examples")
text=text.replace('/* PRESETS */',examples())
target=here.parents[2]/"Waves.html"
if "--write" in sys.argv:
    target.write_text(text,encoding="utf8",newline="\n")
if text!=target.read_text(encoding="utf8"):
    raise ValueError("Rebuild the worksheet")
print("PASS offline paired ERG worksheet, bytes",len(text.encode()))
