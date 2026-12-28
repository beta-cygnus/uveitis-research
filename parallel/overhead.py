"""Exact schedule checks when either or both timing transfers cost extra steps."""
import argparse
from collections import Counter
from combined import Y, TAIL, SPECIALIST_TAIL, read, verify, owners, dag, require

MODES = ("recipient", "shared", "sequential")
OPTIONS = ((6,), (10,), (6, 10))


def witness(moved, mode):
    """After step eight, list one column per specialist. R and L denote setup."""
    first = owners.witness(0)[:8]
    if mode == "recipient":
        # Single transfers can still save one step. Shift Y37 and Y44 earlier.
        if moved == (6,):
            columns = ([7,43,29,50,10,49,9,54,11], [40,0,8,48,51,0,53,55,0],
                       [37,44,"R06",6,46,0,52,56,0], [45,30,0,47,0,0,0,57,0])
        elif moved == (10,):
            columns = ([6,7,43,29,50,49,9,54,11], [40,0,8,48,0,51,53,55,0],
                       [37,44,"R10",10,46,0,52,56,0], [45,30,0,0,47,0,0,57,0])
        else:
            columns = ([7,43,29,50,0,9,49,0,54,11], [40,0,8,48,51,0,55,53,0,0],
                       [37,44,"R06",6,"R10",10,46,52,56,0], [45,30,0,47,0,0,57,0,0,0])
    else:
        # Unmoved timing tasks stay in the corresponding Lead slots.
        a, b = ("L06" if 6 in moved else 6), ("L10" if 10 in moved else 10)
        x, y = (["R06",6] if 6 in moved else [0,0]), (["R10",10] if 10 in moved else [0,0])
        if mode == "shared":
            columns = ([a,7,43,29,b,50,49,9,54,11], [40,0,0,8,48,0,51,53,55,0],
                       [*x,37,44,*y,46,52,56,0], [45,30,0,0,47,0,0,0,57,0])
        else:
            columns = ([a,7,43,b,29,50,49,9,54,11], [40,0,8,48,0,0,51,53,55,0],
                       [37,*x,44,*y,46,52,56,0], [45,30,0,0,0,47,0,0,57,0])

    def label(i):
        return i if isinstance(i, str) else f"Y{i:02d}" if i else ""

    rows = first + list(zip(*columns, strict=True))
    return [[label(i) for i in batch] for batch in rows] + SPECIALIST_TAIL


def check(edges, roles, rows, moved, mode):
    require(mode in MODES and moved in OPTIONS, "Unsupported handoff")
    deps, assigned = edges.copy(), roles.copy()
    load = Counter(roles[k] for k in Y)
    require(load["Lead"] == 18 and load["Rodent"] == 13 and roles["Y11"] == "Lead",
            "Original role loads changed")
    k = len(moved)
    lead = load["Lead"] - k + (k if mode != "recipient" else 0)
    rodent = load["Rodent"] + 2*k
    bound = max(lead, rodent + 1) + len(TAIL)  # all recipient work precedes Y11
    changes = set()
    for i in moved:
        t, r, l = f"Y{i:02d}", f"R{i:02d}", f"L{i:02d}"
        require(roles[t] == "Lead" and t != "Y11", "Unexpected original assignment")
        changes.add(t)
        assigned[r] = "Rodent"
        deps[r] = edges[t]
        if mode != "recipient":
            assigned[l], deps[l] = "Lead", edges[t]
            if mode == "sequential":
                deps[r] = {l}
        deps[t] = edges[t] | {r}

    verify(rows, deps, assigned, 4, bound, changes)
    when = {item: j for j, row in enumerate(rows) for item in row if item}
    for i in moved:
        step = when[f"Y{i:02d}"]
        require(rows[step][2] == f"Y{i:02d}", "Wrong recipient")
        require(when[f"R{i:02d}"] == step - 1, "Recipient setup must immediately precede task")
        if mode != "recipient":
            lag = 1 if mode == "shared" else 2
            require(when[f"L{i:02d}"] == step - lag, "Invalid Lead setup time")
    return bound


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--show", action="store_true", help="show all nine handoff schedules")
    args = cli.parse_args()
    source = dag.ROOT / "tasks.csv"
    edges, roles = read(source)
    yowners, yparents = owners.load(source)
    original = owners.witness(0)
    y, _ = owners.certify(original, yowners, yparents, 0)
    baseline = y + len(TAIL)
    fixed = [[f"Y{i:02d}" if i else "" for i in batch] for batch in original] + SPECIALIST_TAIL
    verify(fixed, edges, roles, 4, baseline, set())
    print("Fixed ownership:", baseline)
    print("Setup moved total saved")
    for mode in MODES:
        for moved in OPTIONS:
            rows = witness(moved, mode)
            bound = check(edges, roles, rows, moved, mode)
            print(mode, "+".join(f"Y{i:02d}" for i in moved), bound, baseline - bound)
            if args.show:
                print("Step", *owners.ROLES)
                for step, batch in enumerate(rows, 1):
                    print(step, *(item or "-" for item in batch))
    print("PASS Fixed schedule and nine optimal schedules with setup costs.")


if __name__ == "__main__":
    main()
