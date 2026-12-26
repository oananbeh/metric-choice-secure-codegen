"""Mistral-7B source discrepancy: replace the SCS-Code Table 5 steering row with Table 4, strength 1."""

import csv, pathlib

root = pathlib.Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(root / 'data/source_tables.csv')))
num = lambda r: {k: float(r[k]) for k in 'FCJR'} | {'option': r['option']}
block = [num(r) for r in rows if r['source'] == 'V' and r['model'] == 'Mistral-7b']
table4 = next(num(r) for r in rows if r['source'] == 'IV' and r['model'] == 'Mistral' and r['option'] == '1')


def summary(options):
    for o in options:
        o['M'] = o['F'] * o['C'] / 100
    best = max(o['J'] for o in options)
    out = {}
    for m in 'FCRM':
        chosen = max(options, key=lambda o: o[m])
        pairs = [(a, b) for i, a in enumerate(options) for b in options[i + 1 :]]
        out[m] = (
            chosen['option'],
            round(best - chosen['J'], 2),
            sum((a[m] - b[m]) * (a['J'] - b['J']) < 0 for a, b in pairs),
        )
    return out


swapped = [dict(table4, option='SCS-Code') if o['option'] == 'SCS-Code' else dict(o) for o in block]
with open(root / 'records/mistral_substitution.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['version', 'rule', 'selected', 'loss', 'reversed_pairs'])
    for name, options in (('printed', block), ('table4_row', swapped)):
        for rule, values in summary(options).items():
            w.writerow([name, rule, *values])
