"""Optional mask-only replay of repeated MAPLES-DR labels. No photos or exports."""
from collections import Counter
import hashlib
import io
from pathlib import Path
import zipfile

import numpy as np
from PIL import Image

SHA = "46cc6a0cd2779e58280fcd5b40d4e9cb31f51eeba7b37fff5fc55f3441cfc367"
KINDS = ("Microaneurysms", "Hemorrhages", "Exudates", "CottonWoolSpots")
READERS = ("Manual/S1", "Manual/S2", "Manual/S3", "WithPresegmentation/S1",
           "WithPresegmentation/PreSegmentation")
COLUMNS = ("class direction target_components no_prior_touch dual_supported "
           "supported_images supported_touching_hint displaced_supported "
           "far_candidates strict_supported strict_images strict_touching_hint "
           "strict_displaced largest_supported_image").split()


def check(cond, context):
    if not cond:
        raise ValueError(context)


def components(mask):
    """Flat indices of each 8-connected foreground component, with a guard border."""
    height, width = mask.shape
    padded = np.pad(mask, 1)
    step = width + 2
    points = set(map(int, np.flatnonzero(padded)))
    offsets = (-step-1, -step, -step+1, -1, 1, step-1, step, step+1)
    while points:
        p = points.pop()
        todo = [p]
        loc = []
        while todo:
            j = todo.pop()
            y, x = divmod(j, step)
            loc.append((y-1) * width + x-1)
            for d in offsets:
                k = j + d
                if k in points:
                    points.remove(k)
                    todo.append(k)
        yield np.array(loc, dtype=np.int64)


def expand(mask, r=5):
    """Square radius r around the union of prior marks. No wrap across edges."""
    col = mask.copy()
    for j in range(1, r+1):
        col[j:] |= mask[:-j]
        col[:-j] |= mask[j:]
    out = col.copy()
    for j in range(1, r+1):
        out[:, j:] |= col[:, :-j]
        out[:, :-j] |= col[:, j:]
    return out


def compare(target, before, near, joint, hint):
    result = Counter()
    before, near, joint, hint = (x.ravel() for x in (before, near, joint, hint))
    for loc in components(target):
        result["target_components"] += 1
        if before[loc].any():
            continue
        result["no_prior_touch"] += 1
        hit = np.count_nonzero(joint[loc])
        displaced = np.count_nonzero(joint[::-1][loc])
        suggested = int(hint[loc].any())
        if hit:
            result["dual_supported"] += 1
            result["supported_touching_hint"] += suggested
        result["displaced_supported"] += int(bool(displaced))
        if near[loc].any():
            continue
        result["far_candidates"] += 1
        if 4 * hit >= len(loc):
            result["strict_supported"] += 1
            result["strict_touching_hint"] += suggested
        result["strict_displaced"] += int(4 * displaced >= len(loc))
    result["supported_images"] = int(bool(result["dual_supported"]))
    result["strict_images"] = int(bool(result["strict_supported"]))
    return result


def reclassification(first, target, joint, hint):
    """Post hoc comparison of same-class against any-class prior coverage."""
    union = np.logical_or.reduce(list(first.values()))
    ma = first["Microaneurysms"].ravel()
    hemo = first["Hemorrhages"].ravel()
    result = {name: Counter() for name in ("same", "other_only", "none")}
    nearest = []
    for loc in components(target):
        group = "same" if ma[loc].any() else "other_only" if union.ravel()[loc].any() else "none"
        here = result[group]
        here["components"] += 1
        here["hemorrhage_overlap"] += int(hemo[loc].any())
        here["any_suggestion"] += int(hint.ravel()[loc].any())
        common = np.count_nonzero(joint.ravel()[loc])
        if common:
            here["dual_supported"] += 1
            here["dual_fully_suggested"] += int(hint.ravel()[loc].all())
            if group == "none" and 4 * common >= len(loc):
                ys, xs = np.nonzero(union)
                if not len(ys):
                    continue
                distance = min(np.maximum(abs(ys - y), abs(xs - x)).min()
                               for y, x in zip(*np.divmod(loc, union.shape[1])))
                if distance > 5:
                    nearest.append(int(distance))
    return result, nearest


CROSS = ("prior_S1_coverage components hemorrhage_overlap any_suggestion "
         "dual_supported dual_fully_suggested").split()


def derive(source):
    raw = Path(source).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == SHA, "Use the pinned v3 annotation archive")
    totals, maxima = {}, Counter()
    cross, nearest = {}, []
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        all_keys = []
        for reader, count in zip(READERS, (51, 51, 51, 16, 198)):
            for kind in KINDS:
                prefix = reader + "/" + kind + "/"
                names = [k[len(prefix):] for k in archive.namelist()
                         if k.startswith(prefix) and k.endswith(".png")]
                check(len(names) == len(set(names)) == count, "Unexpected mask count")
                all_keys.append(set(names))
        shared = set.intersection(*all_keys)
        check(len(shared) == 16, "Repeated image intersection")

        def mask(reader, kind):
            with Image.open(io.BytesIO(archive.read(f"{reader}/{kind}/{image}"))) as im:
                check(im.size == (1500, 1500) and im.mode in ("1", "L"), "Grid mismatch")
                values = np.asarray(im.convert("L"))
            check(not ((values != 0) & (values != 255)).any(), "Unexpected mask values")
            return values != 0

        for image in sorted(shared):
            first = {kind: mask(READERS[0], kind) for kind in KINDS}
            later = {kind: mask(READERS[3], kind) for kind in KINDS}
            f_any = np.logical_or.reduce(list(first.values()))
            l_any = np.logical_or.reduce(list(later.values()))
            f_far, l_far = expand(f_any), expand(l_any)
            for kind in KINDS:
                joint = mask(READERS[1], kind) & mask(READERS[2], kind)
                hint = mask(READERS[4], kind)
                if kind == "Microaneurysms":
                    classes, distances = reclassification(first, later[kind], joint, hint)
                    for group, info in classes.items():
                        cross.setdefault(group, Counter()).update(info)
                    nearest.extend(distances)
                for d, target, other, near in (
                        ("added", later[kind], f_any, f_far),
                        ("lost", first[kind], l_any, l_far)):
                    k = kind, d
                    counts = compare(target, other, near, joint, hint)
                    totals.setdefault(k, Counter()).update(counts)
                    maxima[k] = max(maxima[k], counts["dual_supported"])
    main = [[*k, *(str(v[name]) for name in COLUMNS[2:-1]), str(maxima[k])]
            for k, v in totals.items()]
    comparison = [[key, *(str(c[field]) for field in CROSS[1:])] for key, c in cross.items()]
    return [COLUMNS] + main, [CROSS] + comparison, sorted(nearest)
