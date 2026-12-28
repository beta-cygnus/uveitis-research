"""Certify the N01–N20 unit-cost schedule. No task execution or timing."""
import argparse
import csv
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

TARGET = (20, 11, 9, 7, 7, 7, 6)
GATES = {'Q1': 'F1 T1', 'Q2': 'T3', 'Q3': 'F2 M3'}
TASKS = {f'N{i:02d}' for i in range(1, 21)}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def graph(root):
    with (root/'tasks.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    record = {r['id']: r for r in rows}
    check(len(rows) == len(record), 'duplicate task ID')
    check({k for k in record if k.startswith('N')} == TASKS, 'N task roster')
    check({k for k in record if record[k]['status'] == 'external'} == GATES.keys(),
          'external questions')
    prior = dict(GATES, W7='W6', W6='W2 W3 W4 W5', W1='L12',
                 W2='W1', W3='W1', W4='W1', W5='W1')
    for k, links in prior.items():
        check(record[k]['requires'].split() == links.split(), k+' prerequisites')
        check(all(record[j]['status'] == 'done' for j in links.split()), k+' inputs')
        if k not in GATES:
            check(record[k]['status'] == 'done', k+' status')
    deps = {}
    for k in sorted(TASKS):
        row = record[k]
        state = row['status']
        check(state in ('done', 'active', 'planned'), k+' state')
        links = row['requires'].split()
        check(len(links) == len(set(links)) > 0, k+' prerequisite list')
        check(links == ['W7'] if k == 'N01' else set(links) <= TASKS, k+' prerequisites')
        if state != 'planned':
            check(all(record[j]['status'] == 'done' for j in links), k+' unfinished input')
        if state == 'done':
            artifact = (root/row['artifact']).resolve()
            check(artifact.is_relative_to(root) and artifact.is_file(), k+' evidence path')
        deps[k] = set(links)-{'W7'}
    check(sum(map(len, deps.values())) == 33, 'internal edges')
    return record, deps


def attest(stages, p, deps, minimum):
    check(len(stages) == minimum and all(1 <= len(w) <= p for w in stages), 'capacity or length')
    order = {k: i for i, wave in enumerate(stages) for k in wave}
    check(sum(map(len, stages)) == len(order) and order.keys() == deps.keys(), 'task coverage')
    check(all(order[j] < order[k] for k in deps for j in deps[k]), 'out-of-order prerequisite')


def depth(edges):
    """Longest path ending at each node, measured in tasks."""
    d = {}
    while len(d) < len(edges):
        level = {k: 1+max((d[j] for j in js), default=0)
                 for k, js in edges.items() if k not in d and js <= d.keys()}
        check(level, 'dependency cycle')
        d.update(level)
    return d


def solve(deps):
    before = depth(deps)
    after = depth({k: {j for j in deps if k in deps[j]} for k in deps})
    # Tasks counted for cuts a,b need at least a stages before their own
    # stage and b after it. They must fit in the middle T-a-b stages.
    windows = []
    span = max(before.values())
    for a in range(span):
        for b in range(span):
            n = sum(before[k] > a and after[k] > b for k in deps)
            if n:
                windows.append((a, b, n))
    check(span == 6 and {(1, 1, 18), (1, 2, 16), (1, 4, 7)} <= set(windows),
          'review proof windows')
    for p, target in enumerate(TARGET, 1):
        lower = max(a+b+(n+p-1)//p for a, b, n in windows)
        check(lower == target, 'published lower bound')
        done, stages = set(), []
        while done != deps.keys():
            ready = (k for k in deps if k not in done and deps[k] <= done)
            wave = sorted(ready, key=lambda k: (-after[k], k))[:p]
            check(wave, 'no ready tasks')
            done.update(wave)
            stages.append(wave)
        attest(stages, p, deps, lower)
        print(f'Workers {p}, stages {lower}, speedup {Fraction(20, lower)}, '
              f'occupancy {Fraction(20, p*lower)}')
        print(' | '.join(' '.join(wave) for wave in stages))


def published(root, record, deps):
    doc = (root/'TASKS.md').read_text(encoding='utf8')
    cards = [line.strip('|').split('|') for line in doc.splitlines()
             if re.match(r'^\|\s*N[0-9]+\s*\|', line)]
    order = []
    for cells in cards:
        k, status, evidence, requires = (c.strip() for c in cells)
        order.append(k)
        r = record[k]
        check(status == r['status'] and requires.split() == r['requires'].split(),
              k+' Markdown state or prerequisites')
        check(r['title'] in evidence and r['exit_condition'] in evidence, k+' task description')
        links = re.findall(r'\]\(([^)]+)\)', evidence)
        if status == 'done' or links:
            check(links == [r['artifact']], k+' Markdown link')
    check(len(order) == len(TASKS) and set(order) == TASKS, 'Markdown N rows')
    states = Counter(record[k]['status'] for k in TASKS)
    summary = f"{states['done']} of 20 complete · {states['active']} active · {states['planned']} planned"
    check(summary in doc, 'Markdown totals')

    fence = chr(96)*3
    diagrams = [text for text in doc.split(fence) if text.startswith('mermaid') and 'N01[' in text]
    check(len(diagrams) == 1, 'N diagram')
    diagram = diagrams[0]
    nodes = re.findall(r'^\s*(\w+)\[.*?\]:::(\w+)\s*$', diagram, re.M)
    expected = {(k, record[k]['status']) for k in TASKS | {'W7'}}
    check(len(nodes) == len(expected) and set(nodes) == expected, 'diagram node states')
    edges = re.findall(r'(\w+)\s*-->\s*(\w+)', diagram)
    arcs = {(j, k) for k in TASKS for j in record[k]['requires'].split()}
    check(len(edges) == len(arcs) and set(edges) == arcs, 'diagram dependencies')

    table = doc.split('Stages between N01 and N14', 1)[1].strip().split('\n\n', 1)[0]
    for p, count in enumerate(TARGET[:4], 1):
        row, = re.findall(rf'^\|\s*{p}\s*\|([^|]+)\|', table, re.M)
        if p == 1:
            check(row.strip() == 'Table order', 'serial specification')
            stages = [[k] for k in order]
        else:
            middle = [['N'+k for k in part.split()] for part in row.split('→')]
            stages = [['N01'], *middle, ['N14']]
        attest(stages, p, deps, count)
    proof = (root/'validation/next/parallel/Schedule.md').read_text(encoding='utf8')
    block, = re.findall(r'```text\n(.*?)\n```', proof, re.S)
    seven = [['N'+j for j in line.split()] for line in block.splitlines()]
    attest(seven, 7, deps, TARGET[6])
    print(summary.replace('·', '|'))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    root = cli.parse_args().root.resolve()
    record, deps = graph(root)
    published(root, record, deps)
    solve(deps)
    f = 2*Fraction(TARGET[1], TARGET[0])-1
    for p in (3, 4):
        estimate = TARGET[0]*(f+(1-f)/p)
        print(f'Abstract Amdahl fraction {f}, workers {p}, predicted stages {estimate}, '
              f'relative error {abs(estimate-TARGET[p-1])/TARGET[p-1]}')
    print('PASS 20 equal-duration tasks, 33 internal arrows, W7 complete, three gates open')


if __name__ == '__main__':
    main()
