"""Find all smallest observer sets that preserve available answer distinctions."""
import itertools
import json
from collections import Counter,defaultdict
from math import comb, fsum
from swarm import HERE, MEMBERS, ORDERS, read
from witness import observe


def load():
    votes = read(HERE/'ballots.csv')
    entries = json.loads((HERE/'cases.json').read_text())
    names = ['source']+['/'.join([m,w,o]) for m,w in MEMBERS for o in ORDERS]
    return names, {i['key']: (i['correct'], (observe(i['text'],i['choices'][:2]),)
                              + sum(votes[i['key']][1],())) for i in entries}


def smallest(rows,columns):
    pairs = [(a,b) for (x,a),(y,b) in itertools.combinations(rows.values(),2) if x!=y]
    edges = [frozenset(i for i in columns if a[i]!=b[i]) for a,b in pairs]
    # Every distinguishable pair requires at least one of its witnesses.
    # Satisfying a smaller edge also satisfies any edge containing it.
    constraints = []
    for edge in sorted(set(edges),key=lambda x:(len(x),sorted(x))):
        if edge and not any(smaller <= edge for smaller in constraints):
            constraints.append(edge)

    # Branch on the shortest unsatisfied constraint. Each branch chooses
    # its first used witness and excludes earlier alternatives. Pairwise
    # disjoint remaining constraints need distinct additional witnesses.
    masks = [sum(1<<i for i in edge) for edge in constraints]
    solutions = []
    best = len(columns)+1

    def visit(unsat,chosen):
        nonlocal best
        if not unsat:
            if len(chosen)<best:
                best = len(chosen)
                solutions.clear()
            if len(chosen)==best:
                solutions.append(tuple(sorted(chosen)))
            return
        if len(chosen)>=best or 0 in unsat:
            return
        available = sorted(unsat,key=lambda m:bin(m).count('1'))
        used = 0
        lower = 0
        for m in available:
            if not m & used:
                used |= m
                lower += 1
                if len(chosen)+lower>best:
                    return
        options = available[0]
        banned = 0
        while options:
            bit = options & -options
            options ^= bit
            visit([m & ~banned for m in available if not m & bit],chosen+(bit.bit_length()-1,))
            banned |= bit

    visit(masks,())
    return len(pairs),edges.count(frozenset()),sorted(solutions)


def project(row,ids):
    return tuple(row[i] for i in ids)


def evaluate(train,test,ids):
    table = defaultdict(set)
    for y,row in train.values():
        table[project(row,ids)].add(y)
    result = Counter(dict.fromkeys(['correct','wrong','unseen','conflict'],0))
    for y,row in test.values():
        candidates = table.get(project(row,ids))
        result['unseen' if not candidates else 'conflict' if len(candidates)>1
               else 'correct' if y in candidates else 'wrong'] += 1
    return result


def experiment():
    names,allrows = load()
    families = sorted(set(key.split('-')[0] for key in allrows))
    results = {}
    for method,first in [('votes_only',1),('with_source',0)]:
        output = {}
        columns = list(range(first,len(names)))
        totals = Counter()
        for fold in ['all']+families:
            train = {k:v for k,v in allrows.items() if k.split('-')[0]!=fold}
            test = {k:v for k,v in allrows.items() if k not in train}
            n,missed,opt = smallest(train,columns)
            size = len(opt[0])
            row = dict(train_pairs=n, indistinguishable_pairs=missed, minimum_size=size,
                       tied_panels=len(opt), candidate_sets_through_size=sum(comb(len(columns),k)
                       for k in range(size+1)), first_panel=[names[i] for i in opt[0]])
            if test:
                scores = [evaluate(train,test,ids) for ids in opt]
                row['first_lookup']=scores[0]
                row['mean_correct_over_tied_panels']=sum(s['correct'] for s in scores)/len(scores)
                row['range_correct']=[min(s['correct'] for s in scores),max(s['correct'] for s in scores)]
                totals.update(scores[0])
            output[fold] = row
        output['held_out_total_first'] = totals
        output['held_out_total_mean_correct'] = fsum(output[f]['mean_correct_over_tied_panels'] for f in families)
        results[method] = output
    return results


if __name__=='__main__':
    data = experiment()
    (HERE/'panels.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    for method,output in data.items():
        print(method,output['all'],output['held_out_total_first'],output['held_out_total_mean_correct'])
        for f,r in output.items():
            if isinstance(r,dict) and 'first_lookup' in r:
                print(f,r['minimum_size'],r['tied_panels'],r['first_lookup'],r['range_correct'])
