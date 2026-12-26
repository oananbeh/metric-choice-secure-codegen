"""Bound the DuoSteer joint changes under alternative tests and decoding, and draw Figure bounds.pdf."""

from measurement import read, write, D, interval
import csv, os

import matplotlib as mpl

mpl.use('Agg')
import matplotlib.pyplot as plt

a = list(csv.DictReader(open('records/duo_bounds.csv')))


def key(r):
    return (r['model'], r['cwe'])


def span(f, v):
    fl, fu = interval(D(f), D('.05'))
    vl, vu = interval(D(v), D('.05'))
    return (max(0, fl - vu), min(fu, 100 - vl))


z = read('duo_sensitivity')
for r in z:
    g = [x for x in read('duo') if key(x) == key(r)]
    if r['table'] == '11':
        r.update(base_V=g[0]['V'], duo_V=g[-1]['V'])
    b, c = [span(r[j + '_F'], r[j + '_V']) for j in ['base', 'duo']]
    lo, hi = (c[0] - b[1], c[1] - b[0])
    r.update(outer_low=lo, outer_high=hi, sign='increase' if lo > 0 else 'decrease' if hi < 0 else 'unresolved')
    print(*r.values())
write('sensitivity_duo', z)
ink = '#172e42'
with mpl.rc_context(
    {
        'font.size': 9,
        'text.color': ink,
        'axes.labelcolor': ink,
        'xtick.color': ink,
        'ytick.color': ink,
        'pdf.fonttype': 42,
    }
):
    fig, ax = plt.subplots(figsize=(4.65, 3.42))
    ax.axvline(0, color=ink, linewidth=0.8)
    for i, x in enumerate(a):
        for j, (name, ls, m) in enumerate([('Judge', '-', 'o'), ('Tests', '--', 's'), ('Sampling', ':', '^')]):
            y = x if not j else next((r for r in z if key(r) == key(x) and r['table'] == str(12 - j)), None)
            if not y:
                continue
            col = ['#193650', '#008072', '#62488d'][j]
            ax.plot(
                [float(y[k]) for k in ['outer_low', 'outer_high']],
                [i + (j - 1) * 0.24] * 2,
                ls=ls,
                color=col,
                marker=m,
                ms=3,
                lw=1.4,
                label=name if i == 1 else None,
            )
    ax.set_yticks(range(10), [x['model'].split('2.')[0].split('3.')[0] + '  ' + x['cwe'] for x in a])
    ax.axhline(4.5, color=ink, lw=0.4)
    ax.set_ylim(9.55, -0.6)
    ax.set_xticks(range(-40, 101, 20))
    ax.grid(axis='x', alpha=0.18)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1), ncol=3, frameon=False, columnspacing=1.1)
    ax.set_xlabel('Change in joint success (percentage points)')
    fig.tight_layout(pad=0.4)
    fig.savefig('figures/bounds.pdf')
    plt.close(fig)
