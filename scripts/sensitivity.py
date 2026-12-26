"""Interval stress test, source-weight crossover and Figure weight.pdf (RQ2)."""

from transfer import *
from math import isclose
import itertools

src = read('source_tables')
width = {}
for p in fam:
    for r, t in zip(
        [x for x in src if x['source'] == p], [x for x in read('recheck') if x['source'] == p], strict=True
    ):
        assert all((Q(r[m]) == Q(t[m]) for m in 'FCJR'))
        if p == 'IV':
            width[r['block'], r['option']] = t
print('77 rows (308 metric values) matched separate primary-table parses')
iv = [r for r in src if r['source'] == 'IV']


def edge(x, m, s):
    if m == 'M':
        return edge(x, 'F', s) * edge(x, 'C', s) / 100
    return Q(x[m]) + s * Q(width[x['block'], x['option']]['h' + m])


def edges(group, m, s, excluded):
    return {
        o: mean(
            (mean((edge(x, m, s) for x in group if fam['IV'][x['block']] == f and x['option'] == o)) for f in excluded)
        )
        for o in ['-1', '0', '1']
    }


out = []
fs = set(fam['IV'].values())
for held in sorted(fs):
    low, hi = [edges(iv, 'J', s, [held]) for s in [-1, 1]]
    for m in 'JFCRM':
        a, b = [edges(iv, m, s, fs - {held}) for s in [-1, 1]]
        opts = [k for k in b if b[k] >= max(a.values())]
        worst = max([0] + [hi[i] - low[j] for i in hi for j in opts if i != j])
        out.append(dict(held=held, metric=m, possible=' / '.join(opts), loss_upper=worst))
write('interval_stress', out)
dg = [r for r in src if r['source'] == 'DG1']
data = {}
for o, g in by(dg, 'option'):
    data[o] = [mean((Q(r['J']) for r in g if fam['DG1'][r['block']] == f)) for f in ['Qwen', 'DeepSeek', 'Seed']]
write('family_scores', [dict(method=o, Qwen=q, DeepSeek=d, Seed=s) for o, (q, d, s) in data.items()])


def score(w, o):
    return w * data[o][0] + (1 - w) * data[o][1]


a, b = ('DeepGuard', 'CodeGuard+')
gap = lambda w: score(w, a) - score(w, b)
w0 = -gap(0) / (gap(1) - gap(0))
assert top({k: score(w0, k) for k in data}) == sorted([a, b])
for w in [0, w0, 1]:
    assert max((score(w, k) for k in data)) == max(score(w, a), score(w, b))
print('Threshold', float(w0), 'balanced gap', float(gap(Q(1, 2))))
write(
    'weights',
    [
        dict(qwen_share=w, advantage=gap(w), selected=' / '.join(top({k: score(w, k) for k in data})))
        for w in sorted([Q(i, 100) for i in range(101)] + [w0])
    ],
)
import matplotlib as mpl

mpl.use('Agg')
import matplotlib.pyplot as plt

ink = '#162d46'
accent = '#006c66'
with mpl.rc_context(
    {
        'font.size': 10,
        'text.color': ink,
        'axes.labelcolor': ink,
        'xtick.color': ink,
        'ytick.color': ink,
        'axes.titleweight': 'bold',
        'pdf.fonttype': 42,
    }
):
    fig, (l, r) = plt.subplots(1, 2, figsize=(7.1, 2.6), gridspec_kw={'width_ratios': [1, 1.2]})
    for ax in (l, r):
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.tick_params(length=0)
    l.set_title('A   Joint score difference', loc='left', fontsize=10)
    l.axvline(0, color=ink, lw=0.7)
    for i, (lab, val) in enumerate(
        zip(['DeepSeek', 'Qwen', 'Equal mix', 'Seed'], [gap(0), gap(1), gap(Q(1, 2)), data[a][2] - data[b][2]])
    ):
        l.plot([0, float(val)], [i, i], color=accent, lw=2)
        l.scatter([float(val)], [i], color=accent, s=30, marker='s' if i == 3 else 'o')
        l.text(max(0, float(val)) + 1, i, '%+.2f' % float(val), va='center', fontsize=9)
    l.set_yticks(range(4), ['DeepSeek', 'Qwen', 'Equal mix', 'Seed'])
    l.set_xlim(-9, 26)
    l.set_xticks([-5, 0, 10, 20])
    l.set_ylim(3.6, -0.5)
    l.axhline(2.5, ls=':', lw=0.65, color=ink)
    l.set_xlabel('DeepGuard minus CodeGuard+ (pp)', fontsize=8)
    r.set_title('B   Choice by source weight', loc='left', fontsize=10)
    for o, ls, c in [(a, '-', accent), (b, '--', ink)]:
        r.plot([0, 100], [float(score(i, o)) for i in (0, 1)], color=c, ls=ls, lw=1.8)
    r.axvline(float(w0) * 100, ls=':', lw=1, color=ink)
    r.text(float(w0) * 100, 77.6, '50.93%', ha='center', backgroundcolor='white', fontsize=9)
    r.text(2, 76.45, b, fontsize=9)
    r.text(70, 76.8, a, fontsize=9, color=accent)
    r.set_ylim(68.6, 78.5)
    r.set_xlim(-1, 104)
    r.set_xticks([0, 25, 50, 75, 100])
    r.set_xlabel('Qwen share of source weight (%)', fontsize=9)
    r.set_ylabel('Source joint score (%)', fontsize=9)
    fig.tight_layout(pad=0.35, w_pad=1.5)
    fig.savefig('figures/weight.pdf')
    plt.close(fig)
