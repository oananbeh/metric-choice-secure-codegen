"""Leave-one-model-out loss under two weightings of the remaining models."""

from fractions import Fraction as Q
from statistics import mean
from transfer import read, write, by, fam


def run():
    rows = read('source_tables')
    out = []
    for panel, families in fam.items():
        data = [dict(r, family=families[r['block']]) for r in rows if r['source'] == panel]
        options = sorted({r['option'] for r in data})

        def value(r, m):
            return Q(r['F']) * Q(r['C']) / 100 if m == 'M' else Q(r[m])

        for weighting in ['model', 'family']:
            for m in 'JFCRM':
                losses = []
                for _, test in by(data, 'block'):
                    train = [r for r in data if r['block'] != test[0]['block']]

                    def score(o):
                        z = [r for r in train if r['option'] == o]
                        if weighting == 'model':
                            return mean(value(r, m) for r in z)
                        return mean(mean(value(r, m) for r in g) for _, g in by(z, 'family'))

                    # max keeps the first option in label order for exact ties
                    choice = max(options, key=score)
                    joint = {r['option']: Q(r['J']) for r in test}
                    losses.append(max(joint.values()) - joint[choice])
                out.append(
                    dict(
                        panel=panel,
                        weighting=weighting,
                        rule=m,
                        models=len(losses),
                        positive=sum(x > 0 for x in losses),
                        mean_loss=mean(losses),
                    )
                )
    write('model_holdout', out)


if __name__ == '__main__':
    run()
