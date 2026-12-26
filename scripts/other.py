"""Diagnosis alignment, length control, parameter grids and the DuoSteer validation-tuned comparison."""

from measurement import *

dg = []
for train, g in group(read('alignment'), lambda r: r['train']):
    valid = [r for r in g if r['F1']]
    pick = max(valid, key=lambda r: D(r['F1']))
    for m in ['first', 'last', 'AttnLRP', 'IG']:
        top = max(valid, key=lambda r: D(r[m]))
        dg.append(
            dict(
                train=train,
                n=len(valid),
                metric=m,
                F1_pick=pick['model'],
                alignment_pick=top['model'],
                loss=D(top[m]) - D(pick[m]),
            )
        )
write('diagnosis', dg)
assert sum((r['loss'] > 0 for r in dg)) == 6
write(
    'length_control',
    [
        dict(split=k, **{m: D(g[1][m]) - D(g[0][m]) for m in ['AP', 'top1', 'top10']})
        for k, g in group(read('line'), lambda r: r['split'])
    ],
)
param = []
for k, g in group(read('parameters'), lambda x: x['table']):
    for x in g:
        x['M'] = D(x['F']) * D(x['C']) / 100
    for metric in 'FCJRM':
        win = max(g, key=lambda x: D(x[metric]))
        param.append(
            dict(
                table=k,
                parameter=win['parameter'],
                metric=metric,
                selected=win['value'],
                loss=max((D(x['J']) for x in g)) - D(win['J']),
            )
        )
assert not any((x['loss'] for x in param))
write('parameter_choices', param)
sel = read('selection')
for r in sel:
    g = [x for x in read('duo') if x['model'].startswith('Llama') and x['cwe'] == r['cwe']]
    assert r['test_selected'] == g[-1]['reported']
    r.update(
        baseline=g[0]['reported'],
        validation_change=D(r['validation_selected']) - D(g[0]['reported']),
        selection_gap=D(r['test_selected']) - D(r['validation_selected']),
    )
assert median((r['selection_gap'] for r in sel)) == D('3.2') and sum((r['validation_change'] > 0 for r in sel)) == 4
write('heldout', sel)
