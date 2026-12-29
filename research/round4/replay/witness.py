"""Exploratory comparison using raw task text. No access to labels during prediction."""
import json
import re
from collections import Counter
from swarm import HERE, read, winner, conflicts
from collections import defaultdict


def tokens(s):
    return set(re.findall('[a-z0-9]+',s.lower()))


def observe(text, names):
    # Only supports the four-sentence layout of the source cases.
    parts = text.split('. ')
    if len(parts) != 4:
        return None
    a,b,cue,_ = parts
    indices = []
    for sentence in (a,b):
        hits = [i for i,name in enumerate(names) if tokens(name) <= tokens(sentence)]
        if len(hits) != 1:
            return None
        indices.append(hits[0])
    if indices[0] == indices[1]:
        return indices[0]
    if cue == 'No criterion has been specified':
        return 2
    if not cue.startswith('Use '):
        return None
    overlap = [len(tokens(cue[4:]) & tokens(s)) for s in (a,b)]
    if overlap[0] == overlap[1]:
        return None
    return indices[overlap.index(max(overlap))]


def variants(text):
    a,b,cue,q = text.split('. ')
    yield 'original', text
    yield 'reorder', '. '.join([b,a,cue,q])
    if cue.startswith('Use '):
        yield 'paraphrase', '. '.join([a,b,cue.replace('Use ','Choose by '),q])
        # A page header repeats the cue without changing the facts.
        for i, sentence in enumerate((a,b)):
            facts = [a,b]
            facts[i] = f'Page heading “{cue[4:]}” — {sentence}'
            yield 'aside', '. '.join([*facts,cue,q])


def run():
    votes = read(HERE/'ballots.csv')
    items = json.loads((HERE/'cases.json').read_text())
    results = defaultdict(Counter)
    extra = defaultdict(Counter)
    details = []
    for item in items:
        key = item['key']
        truth,matrix = votes[key]
        if truth != item['correct']:
            raise ValueError('key mismatch')
        flat = sum(matrix,())
        vote = winner(tuple(flat.count(i) for i in range(3)))
        for variant,text in variants(item['text']):
            out = observe(text, item['choices'][:2])
            if variant == 'original':
                extra[(matrix,out)][truth] += 1
            predictions = {'observe':out}
            if variant == 'original':
                predictions.update(vote=vote, fallback=vote if out is None else out,
                                   fixed_first=0 if out is None else out,
                                   fixed_second=1 if out is None else out)
            for method,x in predictions.items():
                m = results[variant+'_'+method]
                m['n'] += 1
                for category in ('right','wrong','tie_or_defer'):
                    m[category] += int(category == ('tie_or_defer' if x is None else 'right' if x == truth else 'wrong'))
            details.append(dict(case=key,variant=variant,text=text,truth=truth,observed=out))
    return dict(summary=results, combined_minimum_errors=conflicts(extra), records=details)


if __name__ == '__main__':
    data = run()
    (HERE/'witness.json').write_text(json.dumps(data, sort_keys=True,indent=2)+'\n')
    print(json.dumps(data['summary'],indent=2))
    print("Combined minimum errors", data['combined_minimum_errors'])
