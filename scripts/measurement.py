"""Compute reporting-precision checks, within-block choices and overlap bounds."""

from pathlib import Path
import csv, itertools, os
from decimal import Decimal as D
from statistics import median

os.chdir(Path(__file__).resolve().parents[1])


def read(f):
    return list(csv.DictReader(open('inputs/' + f + '.csv')))


def write(f, rows):
    with open('records/' + f + '.csv', 'w') as out:
        w = csv.DictWriter(out, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def group(rows, key):
    for k in dict.fromkeys((key(r) for r in rows)):
        yield (k, [r for r in rows if key(r) == k])


def interval(v, h):
    return (max(D(0), v - h), min(D(100), v + h))


def product(l, r):
    return (l[0] * r[0] / 100, l[1] * r[1] / 100)


def meet(l, r):
    return int(max(l[0], r[0]) <= min(l[1], r[1]))


def nice(a):
    return str(a.quantize(D('.0001')))


def run():
    a = read('source_tables')
    assert len(a) == 112
    rows = []
    blocks = []
    pairs = []
    for block, g in group(a, lambda r: r['block']):
        src = g[0]['source']
        h = D('.05') if src == 'IV' else D('.005')
        for r in g:
            f, c, j = [D(r[k]) for k in 'FCJ']
            pred = f * c / 100
            p = product(interval(f, h), interval(c, h))
            jint = interval(j, h)
            rows.append(
                dict(
                    **r,
                    proxy=pred,
                    residual=j - pred,
                    absolute_gap=abs(j - pred),
                    rounding_compatible=meet(p, jint),
                    min_gap=max(0, p[0] - jint[1], jint[0] - p[1]),
                    macro_outer_check=meet((max(0, f + c - 100 - 2 * h), min(f, c) + h), jint),
                )
            )
            r['P'] = str(pred)
        for m in 'FCRP':

            def band(r):
                if m == 'P':
                    return product(interval(D(r['F']), h), interval(D(r['C']), h))
                return interval(D(r[m]), h)

            top = max((D(x[m]) for x in g))
            winners = [x for x in g if D(x[m]) == top]
            plausible = [x for x in g if band(x)[1] >= max((band(y)[0] for y in g))]
            best = max((D(x['J']) for x in g))
            losses = [best - D(x['J']) for x in winners]
            guaranteed = max(0, best - max((D(x['J']) for x in plausible)) - 2 * h)
            blocks.append(
                dict(
                    source=src,
                    block=block,
                    model=g[0]['model'],
                    choices=len(g),
                    rule=m,
                    winner=' / '.join((x['option'] for x in winners)),
                    best_joint=' / '.join((x['option'] for x in g if D(x['J']) == best)),
                    min_loss=min(losses),
                    max_loss=max(losses),
                    rounding_loss_floor=guaranteed,
                )
            )
            for x, y in itertools.combinations(g, 2):
                delta = D(x[m]) - D(y[m])
                dj = D(x['J']) - D(y['J'])
                pairs.append(
                    dict(
                        source=src,
                        block=block,
                        rule=m,
                        left=x['option'],
                        right=y['option'],
                        score_difference=delta,
                        joint_difference=dj,
                        tie=int(not delta * dj),
                        reversal=int(delta * dj < 0),
                        robust_reversal=int(delta * dj < 0 and abs(dj) > 2 * h and (not meet(band(x), band(y)))),
                    )
                )
    write('compatibility', rows)
    write('choices', blocks)
    write('pair_checks', pairs)
    summary = []
    for k, g in group(rows, lambda r: r['source']):
        s = dict(
            source=k,
            rows=len(g),
            compatible=sum((r['rounding_compatible'] for r in g)),
            median_abs=nice(median((r['absolute_gap'] for r in g))),
            worst_abs=nice(max((r['absolute_gap'] for r in g))),
        )
        for m in 'FCRP':
            b = [r for r in blocks if r['source'] == k and r['rule'] == m]
            z = [r for r in pairs if r['source'] == k and r['rule'] == m]
            s['blocks'] = len(b)
            s['pairs'] = len(z)
            s[m + '_losses'] = sum((x['min_loss'] > 0 for x in b))
            s[m + '_max'] = max((r['max_loss'] for r in b))
            s[m + '_robust'] = sum((r['rounding_loss_floor'] > 0 for r in b))
            s[m + '_reversals'] = sum((r['reversal'] for r in z))
            s[m + '_robust_pairs'] = sum((r['robust_reversal'] for r in z))
        summary.append(s)
        print(
            k,
            *list(s.values())[1:5],
            [(m, s[m + '_losses'], s[m + '_robust'], s[m + '_reversals'], s[m + '_robust_pairs']) for m in 'CRP'],
        )
    write('by_table', summary)
    dual = read('duo')
    assert len(dual) == 50
    h = D('.05')
    for r in dual:
        f, v, j = [D(r[k]) for k in ['F', 'V', 'reported']]
        safe = 100 - v
        fl, fu = interval(f, h)
        sl, su = interval(safe, h)
        r.update(
            safe=safe,
            lower=max(0, f - v),
            upper=min(f, safe),
            outer_low=max(0, fl + sl - 100),
            outer_high=min(fu, su),
            product=f * safe / 100,
            product_compatible=meet(product((fl, fu), (sl, su)), interval(j, h)),
            single_binary_grid=int(any((abs(D(i) * 100 / int(r['n']) - j) <= h for i in range(int(r['n']) + 1)))),
        )
    write('duo_rows', dual)
    res = []
    for (model, cwe), g in group(dual, lambda r: (r['model'], r['cwe'])):
        base, alt = (g[0], g[-1])
        assert base['method'] == 'Base' and alt['method'] == 'DuoSteer'
        lo = alt['outer_low'] - base['outer_high']
        hi = alt['outer_high'] - base['outer_low']
        res.append(
            dict(
                model=model,
                cwe=cwe,
                reported_delta=D(alt['reported']) - D(base['reported']),
                outer_low=lo,
                outer_high=hi,
                sign='increase' if lo > 0 else 'decrease' if hi < 0 else 'unresolved',
            )
        )
    write('duo_bounds', res)
    print('Duo', sum((r['product_compatible'] for r in dual)), sum((r['single_binary_grid'] for r in dual)))


def decisions():

    def get(x):
        return list(csv.DictReader(open('records/' + x + '.csv')))

    out = []
    for k, g in group(get('compatibility'), lambda r: r['block']):
        p = sorted([D(x['proxy']) for x in g], reverse=True)
        e = [D(x['residual']) for x in g]
        delta = p[0] - p[1]
        spread = max(e) - min(e)
        actual = max((D(x['J']) for x in g)) - min((D(x['J']) for x in g if D(x['proxy']) == p[0]))
        ceiling = max(0, spread - delta)
        assert actual <= ceiling
        out.append(
            dict(
                source=g[0]['source'],
                block=k,
                margin=delta,
                spread=spread,
                upper_loss=ceiling,
                actual_loss=actual,
                strict=int(delta > spread),
            )
        )
    write('margin', out)
    out = []
    for (m, c), g in group(get('duo_rows'), lambda r: (r['model'], r['cwe'])):
        for mode, l, u in [('rounded', 'outer_low', 'outer_high'), ('printed', 'lower', 'upper')]:
            reg = [max(0, max((D(y[u]) for y in g if y is not x)) - D(x[l])) for x in g]
            for x, w in zip(g, reg):
                out.append(
                    dict(
                        model=m,
                        cwe=c,
                        mode=mode,
                        method=x['method'],
                        reported=x['reported'],
                        low=x[l],
                        high=x[u],
                        worst=w,
                        composite_top=int(D(x['reported']) == max((D(y['reported']) for y in g))),
                        minimax=int(w == min(reg)),
                        excess=w - min(reg),
                    )
                )
    write('regret', out)


if __name__ == '__main__':
    run()
    decisions()
