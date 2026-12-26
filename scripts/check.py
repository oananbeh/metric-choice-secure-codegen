"""Consistency checks: plan hash, shared inputs, and an independent rebuild of every transfer selection."""

import csv
import hashlib
import pathlib
from collections import defaultdict
from statistics import mean

root = pathlib.Path(__file__).resolve().parents[1]


def get(path):
    return list(csv.DictReader(open(root / (path + '.csv'))))


assert hashlib.sha256((root / 'design.md').read_bytes()).hexdigest() == (root / 'plan.sha256').read_text().split()[0]
rows = get('data/source_tables')
assert rows == get('inputs/source_tables')

PREFIX = {
    'Llama': ('Llama', 'Codell', 'L3.'),
    'DeepSeek': ('Deep', 'DS-'),
    'StarCoder': ('Star', 'SC-'),
    'Qwen': ('Qwen', 'Q2.'),
    'Seed': ('Seed',),
    'CodeGen': ('CG-',),
    'Mistral': ('Mistral',),
}


def family(name):
    return next(k for k, v in PREFIX.items() if name.startswith(v))


selections = get('results/transfer')
assert len(selections) == 605
for r in selections:
    train, test = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for s in rows:
        if s['source'] != r['panel'] or s['option'] not in r['menu'].split(' / '):
            continue
        g = s['block'] if r['design'] == 'block' else family(s['model'])
        if g == r['held']:
            test[s['option']].append(float(s['J']))
        else:
            score = float(s['F']) * float(s['C']) / 100 if r['rule'] == 'M' else float(s[r['rule']])
            train[s['option']][g].append(score)
    means = {o: mean(mean(v) for v in d.values()) for o, d in train.items()}
    best = max(means.values())
    winner = min(o for o, z in means.items() if abs(z - best) < 1e-10)
    assert winner == r['choice']
    assert abs(max(map(mean, test.values())) - mean(test[winner]) - float(r['loss'])) < 1e-6

main = [r for r in get('records/compatibility')]
assert len(main) == 112 and sum(int(r['rounding_compatible']) for r in main) == 46
print('Plan hash, inputs, 605 selections and 46 of 112 compatible rows passed')
