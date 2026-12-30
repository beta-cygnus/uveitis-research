"""Generate all three candidate tables in memory and check them independently."""
from pathlib import Path
import subprocess
import sys

here=Path(__file__).resolve().parent
run=[sys.executable, "-B", "-S"]
for generator,mode,extra in (("check.py","--exact",[]),("check.py","--exact",["--interior"]),
                             ("positive.py","--positive",[])):
    rows=subprocess.check_output(run+[str(here.parent/"fourfit"/generator),"--json"]+extra,cwd=here)
    subprocess.run(run+["audit.py",mode],input=rows,cwd=here,check=True)
print("PASS three independent table replays")
