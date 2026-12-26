"""Rebuild the duplicate list and check the record counts of the search and screening appendix.

The original deduplication script was not preserved. This version was rewritten afterwards from the
documented rule and is checked against the saved list.
"""

import csv
import pathlib
import re
from collections import Counter

root = pathlib.Path(__file__).resolve().parents[1]


def get(name):
    return list(csv.DictReader(open(root / 'map' / (name + '.csv'), encoding='utf-8')))


def priority(r):
    """Review status, abstract, DOI, then abstract length. The abstract itself is not distributed."""
    length = int(r['abstract_length'])
    return r['pub_status'] == 'peer-reviewed', length > 0, bool(r['doi']), length


def deduplicate(records):
    """Map each removed record to the kept record and the matching key."""
    seen, removed = {}, {}
    for r in sorted(records, key=priority, reverse=True):
        title = re.sub(r'[^a-z0-9]+', ' ', r['title'].lower()).strip()
        if len(title) < 4:  # almost no Latin letters or digits, two non-English titles
            removed[r['raw_id']] = ('NONE_INVALID_TITLE', 'empty_or_invalid_title')
            continue
        keys = {
            'exact_doi': r['doi'].lower(),
            'exact_arxiv_id': r['arxiv_id'],
            'normalized_title': title if len(title) >= 18 else '',
        }
        match = next((k for k in keys.items() if k[1] and k in seen), None)
        if match:
            removed[r['raw_id']] = (seen[match], match[0])
        else:
            seen.update({k: r['raw_id'] for k in keys.items() if k[1]})
    return removed


raw = get('retrieved_records')
assert len(raw) == 1603
saved = {r['dup_raw_id']: (r['kept_raw_id'], r['match_reason']) for r in get('duplicate_records')}
assert deduplicate(raw) == saved and len(saved) == 211

screened = get('screening_decisions')
assert {r['study_id'] for r in screened} == {r['study_id'] for r in raw if r['raw_id'] not in saved}
assert len(screened) == 1392
assert Counter(r['stage1_decision'] for r in screened) == {'EXCLUDE': 1124, 'PASS': 268}
assert Counter(r['stage2_decision'] for r in screened) == {'NA': 1124, 'INCLUDE': 135, 'EXCLUDE': 133}
assert sorted(Counter(r['inclusion_tier'] for r in screened if r['inclusion_tier']).values()) == [7, 14, 114]

exclusions = get('exclusions')
flagged = {r['key'] for r in exclusions if r['flag'] == '1'}
assert len(exclusions) == 1257 and len(flagged) == 290
assert flagged == {r['study_id'] for r in get('rescue_candidates')}
assert sum(r['decision'] == 'recover' for r in exclusions) == 11
assert len(get('challenge')) == 14

log = get('search_log')
capped = [r for r in log if r['database'] == 'OpenAlex' and int(r['total_hits_reported']) > int(r['records_retrieved'])]
assert len(capped) == 6 and sum(int(r['records_retrieved']) for r in log if r['database'] == 'OpenAlex') == 1599

queries = get('queries')
assert Counter(r['channel'] for r in queries) == {'web': 22, 'arXiv full text': 4}
assert len(get('links')) == sum(int(r['hits']) for r in queries) == 246
assert len(get('late_arxiv_check')) == 90

screen = get('screen97')
assert len(screen) == 97
pairs = Counter((r['prior_focus'], r['second']) for r in screen)
assert pairs['include', 'include'] == 24 and pairs['exclude', 'exclude'] == 71
assert pairs['exclude', 'include'] == 1 and pairs['exclude', 'unclear'] == 1

former = get('E3_crosswalk')
assert len(former) == 112 and sum(r['decision'] == 'context' for r in former) == 102
assert sum(r['new'].startswith('Refusal') for r in former) == 51
print('1,603 records, 211 removals and all screening counts passed')
