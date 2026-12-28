"""Published summary statistics only. Computes count limits, never person or eye records."""
import argparse
import csv
from io import StringIO
from pathlib import Path

# Souto et al., Doc Ophthalmol 152 (2026), p. 189, Table 1.
# https://doi.org/10.1007/s10633-025-10080-9 (CC BY 4.0). Transcribed summary facts.
# Eye count, max anterior relapse episodes, SD in hundredths. Mean 0.6, median 0, min 0.
SUBNORMAL = (28,5,140)
NORMAL = (14,4,120)
TOTAL = (42,5,130)
FINDINGS = {"atrophy":9,"fibrosis":12}  # distinct findings may overlap


def fits(group, s, q, k, ddof=1, margin=5, use_sd=True):
    """Integer tests. Include both rounding endpoints conservatively."""
    n,_,sd = group
    if 2*k>=n or abs(100*s-60*n)>margin*n:
        return False
    variance_numerator = (n*q-s*s)*10000
    denominator = n*(n-ddof)
    return (not use_sd or
            (sd-margin)**2 * denominator <= variance_numerator <= (sd+margin)**2 * denominator)


def possible(group,ddof=1,margin=5,use_sd=True):
    # State is a total and a sum of squares. Start with at least one maximum.
    n,high,_ = group
    states = {(high,high**2)}
    out = set()
    for k in range(1,(n-1)//2+1):
        out.update((s,q,k) for s,q in states if fits(group,s,q,k,ddof,margin,use_sd))
        states = {(s+d,q+d*d) for s,q in states for d in range(1,high+1)
                  if 100*(s+d) <= (60+margin)*n}
    return out


def pooled():
    # Check additional consistency with both other columns, using sample SD.
    other = possible(NORMAL)
    return {(s,q,k) for s,q,k in possible(SUBNORMAL)
            if any(fits(TOTAL,s+a,q+b,k+c) for a,b,c in other)}


def limits(n,k_min,k_max,affected):
    # If there are missing relapse rows, bound the strictly recorded zeros only.
    return max(0,affected-(SUBNORMAL[0]-n)-k_max),min(affected,n-k_min)


def rows():
    choices = [
        ("sample_sd",28,possible(SUBNORMAL)),
        ("all_columns_sample_sd",28,pooled()),
        ("population_sd",28,possible(SUBNORMAL,ddof=0)),
        ("wide_rounding",28,possible(SUBNORMAL,margin=10)),
        ("ignore_sd",28,possible(SUBNORMAL,use_sd=False)),
    ]
    for n in (27,26,25):
        choices.append((f"missing_{28-n}",n,possible((n,5,140))))
    for name,n,moments in choices:
        if not moments:
            raise ValueError("Infeasible summaries in "+name)
        counts = sorted({k for s,q,k in moments})
        lo,hi = counts[0],counts[-1]
        rec = dict(assumption=name,n_relapse=n,any_min=lo,any_max=hi,
                   zero_min=n-hi,zero_max=n-lo)
        for label,total in FINDINGS.items():
            a,b = limits(n,lo,hi,total)
            rec[label+"_zero_min"] = a
            rec[label+"_zero_max"] = b
        yield rec


if __name__=="__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    args = ap.parse_args()
    result = list(rows())
    out = StringIO()
    writer = csv.DictWriter(out,fieldnames=result[0].keys(),lineterminator="\n")
    writer.writeheader()
    writer.writerows(result)
    path = Path(__file__).resolve().with_name("limits.csv")
    if args.write:
        path.write_text(out.getvalue(),encoding="ascii",newline="")
    if path.read_text(encoding="ascii")!=out.getvalue():
        raise SystemExit("Unexpected aggregate limits")
    print("PASS eight conditional scenarios using published margins only")
