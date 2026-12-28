"""Independent constructive check, fictional weights. No records read or written."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product


# Index 0..3 = both say rise, A only, B only, neither.
# Within each, field passes before field fails. Each entry gives
# (hidden count, hidden with vertical loss) in units of 1/4096.
# The rates of trace acceptance are applied separately in every such cell.
WORLDS = {
    "none selected": [(0,0),(768,368), (100,16),(156,0), (100,16),(156,0), (312,108),(456,4)],
    "most selected": [(368,0),(400,140), (16,0),(240,84), (16,0),(240,84), (112,0),(656,204)],
    "most accepted loss, whole": [(252,252),(516,4), (60,0),(196,40), (60,0),(196,40), (140,0),(628,176)],
    "most accepted loss, split": [(254,254),(514,0), (60,0),(196,40), (60,0),(196,40), (138,0),(630,178)],
}


def base():
    """Independent 12-bit enumeration of the balanced model, one candidate each."""
    for i in range(4096):
        hidden, shared = bool(i & 1), bool(i & 2)
        x, y, f, g, k = ((i >> j) & 3 for j in (2,4,6,8,10))
        a = x < 3 - hidden
        b = (x if shared else y) < 3 - hidden
        passed = f < (1 if hidden else 3)
        loss = g < (1 if hidden else 3)
        accepted = k < (2 if loss else 3)
        yield (a,b,passed,loss,accepted), hidden


def index(a,b,passed):
    return 4*int(not a) + 2*int(not b) + int(not passed)


def label(keys, plan):
    """Assign hidden status within fixed cells without altering a single key."""
    demand = {}
    for a,b,p,l,t in product((True,False),repeat=5):
        h, hl = plan[index(a,b,p)]
        rate = F(1,2) if l else F(3,4)
        demand[(a,b,p,l,t)] = (hl if l else h-hl) * (rate if t else 1-rate)
    units = max(x.denominator for x in demand.values())
    assert units in (1,2)
    left = {k:int(x*units) for k,x in demand.items()}
    out = []
    for key in keys:
        for _ in range(units):
            out.append((key, left[key]>0))
            left[key] -= int(left[key]>0)
    assert all(x==0 for x in left.values())
    return out, units


def verify(records, units, keys):
    assert len(records)==units*len(keys)
    assert all(key==keys[i//units] for i,(key,_) in enumerate(records))
    hidden_read = Counter()
    hidden_field = hidden_loss = 0
    cells = defaultdict(Counter)
    outcome = Counter()
    for (a,b,p,l,t), hidden in records:
        if hidden:
            hidden_read[a,b] += 1
            hidden_field += int(p)
            hidden_loss += int(l)
        cells[hidden,a,b,p,l][t] += 1
        if a and b and p:
            outcome["selected"] += 1
            outcome["selected loss"] += int(l)
            outcome["accepted"] += int(t)
            outcome["accepted loss"] += int(l and t)
            outcome["hidden"] += int(hidden)
            outcome["hidden accepted"] += int(hidden and t)
            outcome["hidden accepted loss"] += int(hidden and t and l)
    # The complementary class margins follow from unchanged record keys.
    assert [hidden_read[k] for k in product((True,False),repeat=2)] == [
        units*v for v in (768,256,256,768)]
    assert hidden_field==hidden_loss==512*units
    for (*_,loss), counts in cells.items():
        assert counts[True] == (1 if loss else 3)*counts[False]
    assert [outcome[k] for k in ("selected","selected loss","accepted","accepted loss")] == [
        units*v for v in (1200,804,699,402)]
    return tuple(F(outcome[k],units) for k in
                 ("hidden","hidden accepted","hidden accepted loss"))


def main():
    initial = list(base())
    keys = [k for k,_ in initial]
    # These margins alone give the upper bounds in the note.
    assert sum(not (a and b) and p for a,b,p,_,_ in keys)==848
    assert sum(not (a and b) and not p and not l for a,b,p,l,_ in keys)==764
    assert sum(a and b and not p for a,b,p,_,_ in keys)==912
    assert sum(a and b for a,b,_,_,_ in keys)==2112
    assert sum(p for _,_,p,_,_ in keys)==2048
    print("Hidden among selected / accepted / accepted with loss")
    assert verify(initial,1,keys)==(192,132,24)
    print("factorized: 192 / 132 / 24")
    expected = [(0,0,0), (368,276,0), (252,126,126), (254,127,127)]
    for (name, plan), target in zip(WORLDS.items(),expected):
        records,units = label(keys,plan)
        answer = verify(records,units,keys)
        assert units==(2 if name.endswith("split") else 1)
        assert answer==target
        print(name, "/".join(map(str,answer)))
    # Maxima of necessary count constraints. The constructions attain each.
    assert max(min(h,508-h) for h in range(369))==254
    assert 3*514 % 4 != 0
    print("PASS. All 32 cells retained. These are examples, not animal counts.")


if __name__=="__main__":
    main()
