"""Exact finite replay of stored, constrained choices. Python 3.9+, offline."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import comb, factorial
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = '595eff2dc2d76ae1198b3ee3388c7cef327a989d4d498416f9ac632fb53e5d10'
ORDERS = tuple('p'+''.join(o) for o in permutations('012'))
MEMBERS = tuple(product(('small', 'base'), ('ordinary', 'controlled', 'example', 'detailed')))
METRICS = ('n', 'right', 'wrong', 'tie', 'unanimous_right', 'unanimous_wrong',
           'ask_needed', 'useful_ask', 'missed_direct', 'unnecessary_ask')


def read(path):
    records = defaultdict(dict)
    truth = {}
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            key = r['case']
            family, flip, kind = key.split('-')
            if not family or flip not in ('0','1') or kind not in ('known0','known1','missing','same'):
                raise ValueError(key)
            truth[key] = 2 if kind == 'missing' else int(flip) ^ (kind == 'known1')
            pos, choice = int(r['position']), int(r['choice'])
            order = r['order']
            cell = ((r['model'], r['condition']), order)
            if cell in records[key] or order not in ORDERS or pos not in range(3):
                raise ValueError('duplicate or invalid record')
            if int(order[1+pos]) != choice or int(r['truth']) != truth[key]:
                raise ValueError('selection or key mismatch')
            records[key][cell] = choice
    if len(records) != 56 or any(set(r) != set(product(MEMBERS, ORDERS)) for r in records.values()):
        raise ValueError('incomplete coverage')
    return {key: (truth[key], tuple(tuple(row[m,o] for o in ORDERS) for m in MEMBERS))
            for key, row in records.items()}


def add(v, x):
    a,b,c = v
    return (a+(x==0), b+(x==1), c+(x==2))


def separate(matrix):
    # Each member can be absent, or present exactly once under one order.
    d = Counter({(0,0,0): 1})
    for row in matrix:
        hist = Counter(row)
        nxt = d.copy()
        for v,n in d.items():
            for x,m in hist.items():
                nxt[add(v,x)] += n*m
        d = nxt
    del d[0,0,0]
    return d


def shared(matrix):
    return sum((separate([(x,) for x in column]) for column in zip(*matrix)), Counter())


def balanced(matrix):
    # Assign each of the six orders to a distinct member, without replacement.
    d = Counter()
    for ids in permutations(range(len(matrix)), 6):
        votes = [matrix[i][j] for j,i in enumerate(ids)]
        d[votes.count(0),votes.count(1),votes.count(2)] += 1
    return d


def winner(v):
    return v.index(max(v)) if v.count(max(v)) == 1 else None


def score(d, truth):
    out = defaultdict(lambda:Counter(dict.fromkeys(METRICS,0)))
    for v,n in d.items():
        k = sum(v)
        w = winner(v)
        m = out[k]
        m['n'] += n
        m['tie' if w is None else 'right' if w == truth else 'wrong'] += n
        if max(v) == k:
            m['unanimous_right' if w == truth else 'unanimous_wrong'] += n
        if truth == 2:
            m['ask_needed'] += n
            if w is not None:
                m['useful_ask' if w == 2 else 'missed_direct'] += n
        elif w == 2:
            m['unnecessary_ask'] += n
    return out


def expected(design, k):
    if design == 'separate':
        return comb(8,k)*6**k
    if design == 'shared':
        return comb(8,k)*6
    if design == 'balanced':
        return comb(8,6)*factorial(6)
    return 1


def conflicts(groups):
    # Even a rule fitted in hindsight must miss this many if it sees only key g.
    return sum(sum(c.values()) - max(c.values()) for c in groups.values())


def run():
    path = HERE / 'ballots.csv'
    if hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest() != DIGEST:
        raise ValueError("Expected the pinned table. Regenerate with extract.py.")
    total = defaultdict(lambda:defaultdict(Counter))
    by_case = {}
    groups = defaultdict(lambda:defaultdict(Counter))
    for key,(truth,matrix) in sorted(read(path).items()):
        flat = sum(matrix, ())
        counts = tuple(flat.count(i) for i in range(3))
        one = winner(counts)
        details = {'truth':truth, 'counts':counts, 'winner':one}
        for name, feature in [('plurality',one), ('histogram',counts), ('ordered_ballots',matrix)]:
            groups[name][feature][truth] += 1
        for name,dist in [('separate',separate(matrix)), ('shared',shared(matrix)),
                          ('balanced',balanced(matrix)), ('all_orders',{counts:1})]:
            rows = score(dist, truth)
            for k,row in rows.items():
                if row['n'] != expected(name,k) or row['right']+row['wrong']+row['tie'] != row['n']:
                    raise ArithmeticError((key,name,k))
                total[name][k].update(row)
            details[name] = rows
        by_case[key] = details
    collisions = {name:{'distinct':len(g),'minimum_errors':conflicts(g)} for name,g in groups.items()}
    return {'metrics':total, 'cases':by_case, 'information_loss':collisions}


if __name__ == '__main__':
    data = run()
    (HERE/'results.json').write_text(json.dumps(data, sort_keys=True, indent=2)+'\n')
    print('design, size, evaluations, correct%, wrong%, tie%, correct unanimous, wrong unanimous, needed asks recovered%')
    for name,rows in data['metrics'].items():
        for k,m in sorted(rows.items()):
            print(name,k,m['n'],*(round(m[x]*100/m['n'],3) for x in ('right','wrong','tie')),
                  m['unanimous_right'],m['unanimous_wrong'],round(m['useful_ask']*100/m['ask_needed'],3))
    print(data['information_loss'])
