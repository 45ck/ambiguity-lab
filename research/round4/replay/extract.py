"""Rebuild the input CSV from the public round-three checkout."""
import csv
import hashlib
import json
import subprocess
import sys
from itertools import permutations
from pathlib import Path

REV = '83a4f5abdbac2d52219584ab92656fad2b4323c0'
HERE = Path(__file__).resolve().parent
WORDS = ('ordinary', 'controlled', 'example', 'detailed')


def build(repo):
    directory = repo / 'research' / 'round3'
    for filename in ('small.json', 'base.json', 'cases.py'):
        blob = subprocess.check_output(['git', '-C', str(repo), 'show', REV + ':research/round3/' + filename])
        if (directory / filename).read_bytes() != blob:
            raise ValueError(f'{filename} differs from {REV}')
    sys.path.insert(0, str(repo))
    from research.round3.cases import cases
    items = list(cases())
    if len(items) != 56 or len({i['key'] for i in items}) != 56:
        raise ValueError("wrong case count")
    rows = []
    for model in ('small', 'base'):
        data = json.loads((directory / (model + '.json')).read_text())
        if data['model'] != model or len(data['responses']) != 1456:
            raise ValueError("unexpected source")
        for item in items:
            key = item['key']
            for word in WORDS:
                for order in map(''.join, permutations('012')):
                    rec = data['responses'][f'{key}/{word}/{order}']
                    pos = rec['index']
                    if type(pos) is not int or pos not in (0, 1, 2):
                        raise ValueError('bad selection')
                    rows.append((key, model, word, 'p'+order, pos, int(order[pos]), item['correct']))
    with (HERE / 'ballots.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(('case', 'model', 'condition', 'order', 'position', 'choice', 'truth'))
        w.writerows(rows)
    (HERE / 'cases.json').write_text(json.dumps(items, indent=2) + '\n')
    print(len(rows), 'rows', hashlib.sha256((HERE / 'ballots.csv').read_bytes()).hexdigest())


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
