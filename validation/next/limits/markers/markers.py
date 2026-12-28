"""Offline replay of a single archived electroretinogram. No nonstandard dependencies."""
from __future__ import annotations

import argparse
import bz2
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile, is_zipfile

HERE = Path(__file__).resolve().parent
SHA = "b165d13843bf313af29b3a8c83466b4ef846a5c2a24b4e25e42f56c07f4dfd29"
# Byte offsets in this one uncompressed, hash-pinned RDX2 object, never R code.
# Recording -> (trial matrix header, time vector header, number of columns).
MATRIX = {1: (82, 36001, 5), 2: (48508, 84345, 5), 5: (276138, 306372, 4),
          6: (318323, 348557, 4), 9: (517856, 542487, 3), 10: (554438, 579069, 3)}
RADII = [1, 2, 4, 8]


def require(ok, what):
    if not ok:
        raise ValueError(what)


def archive(path):
    if is_zipfile(path):
        with ZipFile(path) as z:
            member = z.getinfo("S1_ERGtools2_0.8.5/ERGtools2/data/ERG.rda")
            require(member.file_size == 179839, "wrong S1 member length")
            blob = z.read(member)
    else:
        blob = path.read_bytes()
    require(sha256(blob).hexdigest() == SHA, "wrong example data")
    raw = bz2.decompress(blob)
    require(raw.startswith(b"RDX2\nX\n") and len(raw) == 730646, "unexpected serialization")

    def vec(at, n, fmt="d"):
        tag, nn = unpack_from(">II", raw, at)
        require((tag & 255, nn) == (14 if fmt == "d" else 13, n), "unexpected vector")
        return unpack_from(f">{n}{fmt}", raw, at + 8)

    def labels(at, n):
        tag, nn = unpack_from(">II", raw, at)
        require((tag & 255, nn) == (16, n), "unexpected text vector")
        p = at + 8
        out = []
        for _ in range(n):
            t, size = unpack_from(">II", raw, p)
            require(t & 255 == 9, "unexpected string")
            out.append(raw[p+8:p+8+size].decode("ascii"))
            p += size + 8
        return out

    require(labels(727215, 2) == ["a", "B"] and vec(727241, 2, "i") == (-(2**31), 1),
            "not shared a and B markers")
    require(labels(726024, 12) == ["ERG", "ERG", "OP", "OP"] * 3 and
            labels(726214, 12) == ["RE", "LE"] * 6, "unexpected channels or eyes")
    require(vec(726839, 3) == (0.01, 1, 3) and labels(726871, 3) == ["DA"] * 3 and
            labels(726909, 3) == ["Flash"] * 3, "unexpected stimulus")
    require(vec(727431, 12, "i") == tuple(i for i in MATRIX for _ in range(2)) and
            vec(727487, 12, "i") == (1, 2) * 6, "unexpected marker order")
    sec = vec(727543, 12)
    for j, (rec, (where, time, n)) in enumerate(MATRIX.items()):
        ms = vec(time, 699)
        require(ms == tuple(i/2 - 50 for i in range(699)), "unexpected grid")
        a, b = [round(2000*t) + 100 for t in sec[2*j:2*j+2]]
        require(max(abs(ms[a] - sec[2*j]*1000), abs(ms[b] - sec[2*j+1]*1000)) < 1e-9,
                "off-grid stored marker")
        vals = vec(where, 699*n)
        samples = [tuple(F(v)/1000 for v in vals[k*699:(k+1)*699]) for k in range(n)]
        yield rec, a, b, samples


def mean(z):
    z = list(z)
    return sum(z) / len(z)


def fmt(x):
    return f"{float(x):.10f}"


def derive(source):
    marker, simultaneous, split, peak = [], [], [], []
    changes = {}
    exact = {}
    for rec, a, b, samples in archive(source):
        n = len(samples)
        all_ids = tuple(range(n))

        def average(ids, t):
            return mean(samples[i][t] for i in ids)

        def level(ids):
            N = mean(average(ids, t) for t in range(100))
            A = N - average(ids, a)
            D = [average(ids, b+j) - N for j in (-1, 0, 1)]
            Aearly = N - average(ids, a-1)
            require(min(A, Aearly, *D) > 0, "nonpositive magnitude")
            return A, Aearly, D

        def movement(ids):
            return {j: average(ids, a)-average(ids, a+j) for j in range(-8, 9)}

        A, _, D = level(all_ids)
        change = changes[rec] = movement(all_ids)
        leave = [movement(ids) for ids in combinations(all_ids, n-1)]
        for j, u in change.items():
            # Separate check using the B distance on each sweep, then averaging.
            old_B = mean(row[b]-row[a] for row in samples)
            new_B = mean(row[b]-row[a+j] for row in samples)
            require(new_B-old_B == u and new_B-(A+u) == D[1], "shared offset identity")
        for r in RADII:
            J = range(-r, r+1)
            low, high = min(change[k] for k in J), max(change[k] for k in J)
            maxima = [max(z[k] for k in J) for z in leave]
            best = max(J, key=change.get)
            marker.append([rec, (a-100)/2, (b-100)/2, r, fmt(low), fmt(high), best,
                           fmt(max(abs(z[k]) for z in leave for k in J)), fmt(min(maxima)),
                           fmt(max(maxima)), int(A+low > 0)])
        if rec < 5:
            continue
        # Post hoc. Re-use the identical waveform with the peak time displaced.
        for k in (-1, 1):
            g = D[1+k]/D[1]
            u = A*(1-g)
            require(g*A+u == A and g*(A+D[1])+u == A+D[1+k], "fixed trace")
            peak.append([rec, k, *map(fmt,(D[1+k]-D[1], g, u, u+change[k]))])
        exact[rec] = []
        for m, ids in enumerate(combinations(all_ids, n//2)):
            if n == 4 and 0 not in ids:
                continue  # The complementary orientation is recovered on replay.
            A, E, D = level(ids)
            C, H, W = level([i for i in all_ids if i not in ids])
            g = W[1]/D[1]
            u = C-g*A
            require(u == (C+W[1])-g*(A+D[1]), "split offset identity")
            split.append([rec, m+1, *map(fmt,(g, u, H-g*E, min(W)/max(D), max(W)/min(D)))])
            exact[rec].extend([(g, min(W)/max(D), max(W)/min(D)),
                               (1/g, min(D)/max(W), max(D)/min(W))])
    # Check the interval calls before any decimal conversion.
    for i, goal in ((5, (36,12)), (6, (26,0))):
        fits, unit = 0, 0
        for (x,l,h),(y,a,b) in product(exact[i],exact[i+4]):
            require(x != y, "exact common split ratio")
            fits += l <= b and a <= h
            unit += l <= 1 <= h and a <= 1 <= b
        require((fits,unit) == goal, "exact peak check")
    for side, rec in (("R", 5), ("L", 6)):
        for r in RADII:
            J = range(-r, r+1)
            d, h = changes[rec], changes[rec+4]
            simultaneous.append([side, r, fmt(min(max(d[j],h[j]) for j in J)),
                                 fmt(max(min(d[j],h[j]) for j in J))])
    return {"markers": [["rec","a_ms","b_ms","radius","min_uv","max_uv","argmax_samples",
                         "delete_abs_max_uv","delete_max_lower_uv","delete_max_upper_uv",
                         "all_A_positive"]] + marker,
            "shared": [["eye","radius","both_down_uv","both_up_uv"]] + simultaneous,
            "peak": [["rec","shift_samples","delta_D_uv","g","peak_only_u_uv",
                      "both_shifted_u_uv"]] + peak,
            "splits": [["rec","partition","g","u_uv","u_early_uv","g_B_low","g_B_high"]] + split}


def summary(folder=HERE):
    def read(name):
        with (folder / (name + ".csv")).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    x, h, s, p = map(read, ("markers", "shared", "splits", "peak"))
    require([(int(z["rec"]),int(z["radius"])) for z in x] == list(product(MATRIX,RADII)), "radii")
    require([(z["eye"],int(z["radius"])) for z in h] == list(product("RL",RADII)), "eyes")
    require([(int(z["rec"]),int(z["partition"])) for z in s] ==
            list(product([5,6,9,10],[1,2,3])), "partitions")
    require([(int(z["rec"]),int(z["shift_samples"])) for z in p] ==
            list(product([5,6,9,10],[-1,1])), "peak rows")
    for rec in MATRIX:
        part = [z for z in x if int(z["rec"]) == rec]
        for k in ("min_uv", "max_uv", "delete_abs_max_uv"):
            y = [abs(F(z[k])) for z in part]
            require(y == sorted(y), "nested voltage bounds")
        if rec >= 5:
            require(all(z["all_A_positive"] == "1" and int(z["argmax_samples"]) == -1
                        for z in part), "bright polarity or minimum")
    for z in h:
        a = [y for y in x if y["radius"] == z["radius"] and
             int(y["rec"]) in ((5,9) if z["eye"] == "R" else (6,10))]
        require(max(F(y["min_uv"]) for y in a) <= F(z["both_down_uv"]) <= 0 <=
                F(z["both_up_uv"]) <= min(F(y["max_uv"]) for y in a), "shared timing")
    for z in p:
        ref = next(row for row in x if row["rec"] == z["rec"] and row["radius"] == "1")
        diff = F(z["both_shifted_u_uv"]) - F(z["peak_only_u_uv"])
        expected = F(ref["max_uv" if z["shift_samples"] == "-1" else "min_uv"])
        require(abs(diff-expected) <= F(1,10**9), "same record shift")
        require((F(z["g"])-1)*F(z["delta_D_uv"]) > 0 and
                F(z["peak_only_u_uv"])*F(z["delta_D_uv"]) < 0, "peak sign")
    outcomes = {}
    for z in s:
        g, u, w, l, r = (F(z[k]) for k in ("g","u_uv","u_early_uv","g_B_low","g_B_high"))
        require(0 < l <= g <= r, "peak interval")
        outcomes.setdefault(int(z["rec"]), []).extend([(g,u,w,l,r),(1/g,-u/g,-w/g,1/r,1/l)])
    for rec, block in outcomes.items():
        print("record", rec, "max ratio %.5f |u| %.3f |u earlier| %.3f" %
              tuple(max(abs(z[k]) for z in block) for k in range(3)))
    for rec in (5,6):
        delta, free, unit = [],0,0
        for x, y in product(outcomes[rec],outcomes[rec+4]):
            delta.append(abs(x[0]-y[0])/(x[0]+y[0]))
            a,b = max(x[3],y[3]),min(x[4],y[4])
            free += a<=b
            unit += a<=1<=b
        print("R" if rec == 5 else "L", "relative mismatch %.5f..%.5f%%" %
              (min(delta)*100,max(delta)*100), "common",free,"unit",unit,"of",len(delta))
        require(min(delta) > F(1,10000) and (free,unit) == ((36,12) if rec == 5 else (26,0)),
                "split comparison")


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--source", type=Path, help="optional S1 ZIP or exact ERG.rda")
    args = arg.parse_args()
    if args.source:
        for name, rows in derive(args.source).items():
            with (HERE / (name+".csv")).open(encoding="utf-8",newline="") as f:
                require(list(csv.reader(f)) == [list(map(str,row)) for row in rows], name)
        print("PASS source and derived tables")
    summary()
    print("PASS offline summaries")


if __name__ == "__main__":
    main()
