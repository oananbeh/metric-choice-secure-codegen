"""Deterministic secondary selection analysis. No model calls."""

from fractions import Fraction as Q
from itertools import combinations
from statistics import mean
import csv, os
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])


def read(f):
    return list(csv.DictReader(open('data/' + f + '.csv')))


def write(f, rows):
    with open('results/' + f + '.csv', 'w') as out:
        w = csv.DictWriter(out, fieldnames=rows[0])
        w.writeheader()
        for r in rows:
            w.writerow({k: round(float(v), 7) if isinstance(v, Q) else v for k, v in r.items()})


def by(g, f):
    for v in dict.fromkeys((x[f] for x in g)):
        yield (v, [x for x in g if x[f] == v])


def top(g):
    return sorted((k for k, v in g.items() if v == max(g.values())))


def band(x, m, h, side):

    def value(k):
        return min(100, max(0, Q(x[k]) + side * h))

    return value('F') * value('C') / 100 if m == 'M' else value(m)


fam = {
    'IV': dict(zip(['IV' + str(i) for i in range(6)], 'Llama Llama Mistral DeepSeek Llama StarCoder'.split())),
    'SE8': dict(
        zip(
            ['SE' + x for x in 'L3.1-8B CG-6B L3.2-3B DS-6.7B Q2.5-3B Q2.5-7B SC-3B SC-7B'.split()],
            'Llama CodeGen Llama DeepSeek Qwen Qwen StarCoder StarCoder'.split(),
        )
    ),
    'DG1': dict(zip(['DG' + str(i) for i in range(5)], 'Qwen Qwen DeepSeek DeepSeek Seed'.split())),
}


def run():
    a = read('source_tables')
    folds = []
    summary = []
    for panel, fx in fam.items():
        g = [r for r in a if r['source'] == panel]
        for r in g:
            r['family'] = fx[r['block']]
        opts = sorted(set((x['option'] for x in g)))
        assert all((sorted((x['option'] for x in sub)) == opts for _, sub in by(g, 'block')))
        h = Q(1, 20 if panel == 'IV' else 200)
        for design in ['family', 'block', 'pair']:
            key = 'block' if design == 'block' else 'family'
            rec = []
            for held, test in by(g, key):
                train = [r for r in g if r[key] != held]
                assert not set((x['block'] for x in train)) & set((x['block'] for x in test))

                def score(o, m, side):
                    return mean(
                        (mean((band(x, m, h, side) for x in sub if x['option'] == o)) for _, sub in by(train, key))
                    )

                stats = {(m, side): {o: score(o, m, side) for o in opts} for m in 'JFCRM' for side in [-1, 0, 1]}
                for menu in combinations(opts, 2) if design == 'pair' else [opts]:
                    tgt = {o: mean((Q(x['J']) for x in test if x['option'] == o)) for o in menu}
                    oracle = max(tgt.values())
                    for m in 'JFCRM':
                        values = {o: stats[m, 0][o] for o in menu}
                        winners = top(values)
                        w = winners[0]
                        possible = [o for o in menu if stats[m, 1][o] >= max((stats[m, -1][b] for b in menu))]
                        if m == 'J':
                            ref = w
                            refset = possible
                        diffs = [
                            tgt[j] - tgt[p] + (0 if j == p else 2 * h * s)
                            for s in [-1, 1]
                            for j in refset
                            for p in possible
                        ]
                        rec.append(
                            dict(
                                panel=panel,
                                design=design,
                                held=held,
                                menu=' / '.join(menu),
                                rule=m,
                                choice=w,
                                tied=' / '.join(winners),
                                possible=' / '.join(possible),
                                training_mean=values[w],
                                target_joint=tgt[w],
                                oracle=' / '.join(top(tgt)),
                                loss=oracle - tgt[w],
                                versus_J=tgt[ref] - tgt[w],
                                diff_low=min(diffs),
                                diff_high=max(diffs),
                                loss_floor=max(0, oracle - max((tgt[o] for o in possible)) - 2 * h),
                            )
                        )
            folds += rec
            for m, z in by(rec, 'rule'):
                summary.append(
                    dict(
                        panel=panel,
                        design=design,
                        rule=m,
                        N=len(z),
                        changes=sum((x['versus_J'] != 0 for x in z)),
                        losses=sum((x['loss'] > 0 for x in z)),
                        mean_loss=mean((x['loss'] for x in z)),
                        max_loss=max((x['loss'] for x in z)),
                        signed=mean((x['versus_J'] for x in z)),
                        lower=mean((x['diff_low'] for x in z)),
                        upper=mean((x['diff_high'] for x in z)),
                        robust_losses=sum((x['loss_floor'] > 0 for x in z)),
                    )
                )
    write('transfer', folds)
    write('transfer_summary', summary)
    ext = []
    for k, g in by(read('cweval'), 'group'):
        for budget in ['1', '10', '50']:
            for f in ['F' + budget, 'J1']:
                w = max(g, key=lambda x: Q(x[f]))
                b = max(g, key=lambda x: Q(x['J' + budget]))
                ext.append(
                    dict(
                        source='CWEval ' + g[0]['table'],
                        group=k,
                        budget=budget,
                        rule='F' if f[0] == 'F' else 'J1',
                        choice=w['model'],
                        best=b['model'],
                        loss=Q(b['J' + budget]) - Q(w['J' + budget]),
                    )
                )
    for key, option in [('reminder', 'mode'), ('mode', 'reminder')]:
        for k, g in by(read('bax'), key):
            w = max(g, key=lambda x: Q(x['F']))
            b = max(g, key=lambda x: Q(x['J']))
            ext.append(
                dict(
                    source='BaxBench 2',
                    group=k,
                    budget='1',
                    rule='F',
                    choice=w[option],
                    best=b[option],
                    loss=Q(b['J']) - Q(w['J']),
                )
            )
    write('external', ext)


if __name__ == '__main__':
    run()
