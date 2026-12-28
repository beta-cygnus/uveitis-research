"""Fellow-eye matching and error-bar sensitivity for anonymous plotted changes."""
import argparse
import csv
import hashlib
from io import StringIO
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = "fe67b6e07e806997a9c54efa42165469b8fa474f94e80e73630ccfae23cee2a4"
# center, zero line, cap uncertainty in each direction, in pixels.
TOLS = {"nominal1": (0,0,1), "nominal2": (0,0,2),
        "outer1": (1,1,1), "outer2": (1,1,2), "wide": (2,1,2)}


def pairings(values):
    if not values:
        yield ()
        return
    for j in range(1,len(values)):
        for tail in pairings(values[1:j]+values[j+1:]):
            yield ((values[0],values[j]),)+tail


def sem(vals):
    m = sum(vals)/len(vals)
    return sqrt(sum((v-m)**2 for v in vals)/(len(vals)*(len(vals)-1)))


def joint(ranges):
    return max(0,sum(x for x,y in ranges)-5*(len(ranges)-1)), min(y for x,y in ranges)


def read():
    with (HERE/"centres.csv").open(encoding="ascii",newline="") as f:
        return list(csv.DictReader(f))


def get_y(r):
    return tuple(int(r[f"y{i}"]) for i in range(1,11))


def support(image):
    """Verify chart version and distinct dark centers only. No images written."""
    from PIL import Image
    if hashlib.sha256(image.read_bytes()).hexdigest()!=IMAGE:
        raise ValueError("Different chart version")
    with Image.open(image) as im:
        gray = im.convert("L")
    disk = [(i,j) for i in range(-5,6) for j in range(-5,6) if i*i+j*j<4.7**2]
    for r in read():
        xc = int(r["x"])
        picked = []
        for y in get_y(r):
            options = [(sum(gray.getpixel((x+i,y+j))<60 for i,j in disk),x)
                       for x in range(xc-38,xc+39)
                       if all((x-a)**2+(y-b)**2>=81 for a,b in picked)]
            score,x = max(options)
            if score<56:
                raise ValueError("Check marker support",xc,y)
            picked.append((x,y))
    print("PASS 180 spatially distinct dark marker centers. Caps require visual review.")


def compute(r):
    y = get_y(r)
    z,lo,hi = [float(r[k]) for k in ("zero","top","bottom")]
    mu = sum(y)/10
    mid,half = (hi+lo)/2,(hi-lo)/2
    reported = dict(wave=r["wave"],bar=r["bar"],week=r["week"])
    # Largest residual on the two cap coordinates = center and half-span errors added.
    residual = lambda e: abs(mu-mid)+abs(e-half)
    dot_se = sem(y)
    stats = dict(negative=sum(q>z for q in y), cap_half_px=half, dot_sem_px=dot_se,
                 dot_cap_resid_px=residual(dot_se))
    min_sem = {}
    valid = {key:[] for key in TOLS}
    best = float("inf")
    for pairs in pairings(y):
        se = sem([(a+b)/2 for a,b in pairs])
        both = [min(a,b) for a,b in pairs]
        k = sum(q>z for q in both)
        min_sem[k] = min(min_sem.get(k,float("inf")),se)
        best = min(best,residual(se))
        for key,(e,axis,c) in TOLS.items():
            # Conservative outer screen. Each paired mean shifts by at most e.
            if abs(mu-mid)>c+e or abs(se-half)>c+e/2 or residual(se)>c+1.5*e:
                continue
            valid[key].append((sum(q-e>z+axis for q in both),sum(q+e>z-axis for q in both)))
    stats.update(best_cap_resid_px=best,nominal1_fits=len(valid["nominal1"]),
                 max_both=max(min_sem),min_sem_at_max_both_px=min_sem[max(min_sem)])
    ranges = {"signs":(min(min_sem),max(min_sem))}
    for key,cases in valid.items():
        if not cases:
            raise ValueError("No compatible pairing",reported,key)
        ranges[key] = (min(x for x,y in cases),max(y for x,y in cases))
    def clean(v):
        return f"{v:.4f}" if isinstance(v,float) else v
    return dict(**reported,**{k:clean(v) for k,v in stats.items()},
                **{k:f"{a}-{b}" for k,(a,b) in ranges.items()}),ranges


def tables():
    detail,summary,groups = [],[],{}
    for r in read():
        entry,ranges = compute(r)
        detail.append(entry)
        groups.setdefault((r["wave"],r["bar"]),[]).append(ranges)
    for (wave,bar),triplet in groups.items():
        out = dict(wave=wave,bar=bar)
        for key in triplet[0]:
            a,b = joint([item[key] for item in triplet])
            out[key] = f"{a}-{b}"
        summary.append(out)
    return {"panels":detail,"persistence":summary}


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    ap.add_argument("--image",type=Path,help="optional original Fig 4 WebP, requires Pillow")
    args = ap.parse_args()
    if args.image:
        support(args.image)
    for name,rows in tables().items():
        out = StringIO()
        writer = csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        path = HERE/(name+".csv")
        if args.write:
            path.write_text(out.getvalue(), encoding="ascii",newline="")
        if out.getvalue()!=path.read_text(encoding="ascii"):
            raise SystemExit("Mismatch in "+path.name)
    print("PASS 18 anonymous marker sets, 945 matchings each, six persistence ranges")
