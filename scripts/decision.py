"""Winner and loss of each selection rule in every choice set and every three-setting subset (RQ1)."""

from pathlib import Path
import csv, os, itertools
from decimal import Decimal as D

os.chdir(Path(__file__).resolve().parents[1])


def calculate():
    src = list(csv.DictReader(open('inputs/source_tables.csv')))
    assert len(src) == 112

    def score(r, m):
        return D(r[m])

    def stats(g):
        out = dict(
            source=g[0]['source'],
            block=g[0]['block'],
            model=g[0]['model'],
            options=' / '.join((x['option'] for x in g)),
        )
        best = max((score(r, 'J') for r in g))
        for m in 'FCRJ':
            top = max((score(r, m) for r in g))
            w = [r for r in g if score(r, m) == top]
            lo, hi = (min((score(r, 'J') for r in w)), max((score(r, 'J') for r in w)))
            out[m + '_choice'] = ' or '.join((r['option'] for r in w))
            out[m + '_loss_min'] = float(best - hi)
            out[m + '_loss_max'] = float(best - lo)
        return out

    groups = [[x for x in src if x['block'] == k] for k in dict.fromkeys((x['block'] for x in src))]
    comp = [stats(g) for g in groups]
    grid = groups[0]
    assert [len(g) for g in groups] == [7] + [3] * 20 + [7] * 5 + [10]
    assert [comp[0][m + '_loss_max'] for m in 'FCRJ'] == [0, 0.87, 4.56, 0]
    assert [list(map(D, [a[k] for k in ['option', 'F', 'C', 'J', 'R']])) for a in grid] == [
        list(map(D, x)) for x in list(csv.reader(open('records/sweep.csv')))[1:][::-1]
    ]
    sub = [stats(g) for g in itertools.combinations(grid, 3)]
    for name, l in [('comparison', comp), ('triples', sub), ('source_values', src)]:
        with open('records/' + name + '.csv', 'w') as f:
            w = csv.DictWriter(f, fieldnames=list(l[0]))
            w.writeheader()
            w.writerows(l)
    for a in [comp[:1], comp[1:7], comp[7:13], comp[13:21], comp[21:26], comp[26:], sub]:
        print(
            len(a),
            [
                (
                    m,
                    sum((r[m + '_loss_min'] > 0 for r in a)),
                    sum((r[m + '_loss_max'] > 0 for r in a)),
                    max((r[m + '_loss_max'] for r in a)),
                )
                for m in 'FCR'
            ],
        )


if __name__ == '__main__':
    calculate()
