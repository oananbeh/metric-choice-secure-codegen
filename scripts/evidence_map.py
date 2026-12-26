"""Count the evidence map under alternative scopes (Appendix table of scope sensitivity)."""

import csv
import pathlib

root = pathlib.Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(root / 'records/extraction.csv', encoding='utf-8')))
HYBRIDS = {'DeepGuard', 'SafeEdit', 'LPASS'}
FRAMES = {
    'Prior map': lambda r: r['origin'] != 'attention extension',
    'Extended map': lambda r: True,
    'Text checked': lambda r: r['source'] == 'text',
    'Primary G or D': lambda r: r['task'] in 'GD' and r['key'] != 'CodeSteer',
    'No three hybrids': lambda r: r['method'] not in HYBRIDS,
    'Write only': lambda r: r['access'] == 'write',
}
with open(root / 'records/sensitivity.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['frame', 'N', *'GDIR', *'JSPB'])
    for name, keep in FRAMES.items():
        kept = [r for r in rows if keep(r)]
        tasks = [sum(r['task'] == t for r in kept) for t in 'GDIR']
        outcomes = [sum(r['outcome'] == o for r in kept) for o in 'JSPB']
        w.writerow([name, len(kept), *tasks, *outcomes])
