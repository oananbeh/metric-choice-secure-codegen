"""Reference points for the transfer losses: per-model joint winners and an option chosen uniformly at random."""

import csv
import pathlib
from collections import defaultdict
from fractions import Fraction as Q
from statistics import mean

root = pathlib.Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(root / 'data/source_tables.csv')))
folds = [r for r in csv.DictReader(open(root / 'results/transfer.csv')) if r['design'] == 'family' and r['rule'] == 'J']
FAMILY = {
    'IV': dict(zip(['IV%d' % i for i in range(6)], 'Llama Llama Mistral DeepSeek Llama StarCoder'.split())),
    'SE8': dict(
        zip(
            ['SE' + x for x in 'L3.1-8B CG-6B L3.2-3B DS-6.7B Q2.5-3B Q2.5-7B SC-3B SC-7B'.split()],
            'Llama CodeGen Llama DeepSeek Qwen Qwen StarCoder StarCoder'.split(),
        )
    ),
    'DG1': dict(zip(['DG%d' % i for i in range(5)], 'Qwen Qwen DeepSeek DeepSeek Seed'.split())),
}
winners, reference = [], []
for panel, family in FAMILY.items():
    scores = defaultdict(lambda: defaultdict(list))
    for block in family:
        options = {r['option']: Q(r['J']) for r in rows if r['source'] == panel and r['block'] == block}
        best, second = sorted(options.values(), reverse=True)[:2]
        winner = [o for o, v in options.items() if v == best]
        model = next(r['model'] for r in rows if r['block'] == block and r['source'] == panel)
        winners.append([panel, model, family[block], ' / '.join(winner), float(best), float(best - second)])
        for o, v in options.items():
            scores[family[block]][o].append(v)
    for f, options in scores.items():
        j = {o: mean(v) for o, v in options.items()}
        rule = next(r for r in folds if r['panel'] == panel and r['held'] == f)
        reference.append(
            [
                panel,
                f,
                max(j, key=j.get),
                round(float(max(j.values()) - mean(j.values())), 2),
                round(float(max(j.values()) - min(j.values())), 2),
                round(float(rule['loss']), 2),
            ]
        )
for name, head, data in (
    ('model_winners', ['panel', 'model', 'family', 'joint_winner', 'joint', 'lead'], winners),
    (
        'transfer_reference',
        ['panel', 'held', 'best_option', 'random_choice_loss', 'worst_loss', 'joint_rule_loss'],
        reference,
    ),
):
    with open(root / 'results' / (name + '.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(data)
