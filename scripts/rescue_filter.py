"""Second retrieval rule over the 1,257 exclusions. Needs abstracts, which this package does not distribute.

Usage: python3 scripts/rescue_filter.py abstracts.csv
abstracts.csv has the columns study_id and abstract. The script compares its output with
map/rescue_candidates.csv. The patterns are the ones used for the paper.
"""

import csv
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parents[1]
TOPIC = (
    r'vulnerab|malicious code|malware|secure cod|insecure cod|security of code|code security|security of generated|'
    r'safe.{0,15}code|cryptographic api|software security|smart contract|code generation|buffer overflow|\bcwe\b|'
    r'program repair|source code|verilog|\brtl\b'
)
INTERNAL = (
    r'activation|representational|representation engineering|latent space|residual stream|hidden state|steer|'
    r'sparse autoencoder|neuron|attention head|probing|linear probe|model editing|mechanistic|circuit trac|'
    r'causal trac|knowledge editing|internal representation'
)

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    csv.field_size_limit(10**9)
    abstracts = {r['study_id']: r['abstract'] for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'))}
    found = set()
    for r in csv.DictReader(open(root / 'map/exclusions.csv', encoding='utf-8')):
        title = r['title']
        text = title + ' ' + abstracts[r['key']]
        both = re.search(TOPIC, text, re.I) and re.search(INTERNAL, text, re.I)
        if re.search(TOPIC, title, re.I) or both:
            found.add(r['key'])
    saved = {r['study_id'] for r in csv.DictReader(open(root / 'map/rescue_candidates.csv', encoding='utf-8'))}
    print(len(found), 'flagged,', len(found ^ saved), 'differences from the saved list')
    sys.exit(found != saved)
