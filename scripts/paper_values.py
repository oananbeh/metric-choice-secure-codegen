"""Compare numbers printed in the paper with the regenerated outputs.

The expected values below were copied from the manuscript by hand. The script writes
results/paper_values.csv and fails if any computed value differs at the printed precision.
"""

import csv
import pathlib
from decimal import ROUND_HALF_UP, Decimal
from statistics import mean, median

root = pathlib.Path(__file__).resolve().parents[1]


def get(path):
    return list(csv.DictReader(open(root / (path + '.csv'), encoding='utf-8')))


def pick(rows, **where):
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


checks = []


def check(section, quantity, printed, computed):
    """Round the computed value to the decimals that the paper prints."""
    printed = str(printed)
    if isinstance(computed, str) and not computed.replace('.', '').replace('-', '').isdigit():
        value = computed
    else:
        value = str(Decimal(str(computed)).quantize(Decimal(printed), ROUND_HALF_UP))
    checks.append([section, quantity, printed, value, int(value == printed)])


comparison = get('records/comparison')
MAIN = [r for r in comparison if r['source'] != 'DG2']
choices = [r for r in get('records/choices') if r['source'] != 'DG2']
pairs = get('records/pair_checks')
fit = get('records/compatibility')
margin = [r for r in get('records/margin') if r['source'] != 'DG2']

# RQ1
check('Section 4', 'Main choice sets', 26, len(MAIN))
check('Section 4', 'Rows in the main sets', 102, len([r for r in fit if r['source'] != 'DG2']))
for rule, n in {'F': 9, 'C': 2, 'R': 6, 'P': 2}.items():
    name = 'M' if rule == 'P' else rule
    check(
        'RQ1',
        f'Main sets with joint loss, rule {name}',
        n,
        sum(float(r['min_loss']) > 0 for r in choices if r['rule'] == rule),
    )
TABLE = {  # sets with loss and largest loss for F, C, R, M
    'X': '0 0.00 1 0.87 1 4.56 0 0.00',
    'IV': '2 6.10 0 0.00 0 0.00 0 0.00',
    'V': '2 7.84 0 0.00 3 32.66 1 3.20',
    'SE8': '1 2.82 1 4.46 0 0.00 1 2.82',
    'DG1': '4 17.94 0 0.00 2 17.70 0 0.00',
    'DG2': '0 0.00 1 7.71 1 7.71 0 0.00',
}
for source, cells in TABLE.items():
    cells = cells.split()
    for i, rule in enumerate('FCRP'):
        rows = pick(get('records/choices'), source=source, rule=rule)
        name = 'M' if rule == 'P' else rule
        check(
            'Table: losses',
            f'{source}, {name}, sets with loss',
            cells[2 * i],
            sum(float(r['min_loss']) > 0 for r in rows),
        )
        check(
            'Table: losses',
            f'{source}, {name}, largest loss',
            cells[2 * i + 1],
            max(float(r['max_loss']) for r in rows),
        )
FIT = {  # rows, compatible, median gap, pairs, reversals C, reversals M
    'X': '7 0 3.8326 21 2 1',
    'IV': '18 0 4.2504 18 3 3',
    'V': '18 0 6.2415 18 3 3',
    'SE8': '24 2 2.8077 24 3 1',
    'DG1': '35 35 0.0030 105 19 0',
    'DG2': '10 9 0.0027 45 11 0',
}
for source, cells in FIT.items():
    rows = pick(fit, source=source)
    got = [
        len(rows),
        sum(int(r['rounding_compatible']) for r in rows),
        median(Decimal(r['absolute_gap']) for r in rows),
        len(pick(pairs, source=source, rule='C')),
        len(pick(pairs, source=source, rule='C', reversal='1')),
        len(pick(pairs, source=source, rule='P', reversal='1')),
    ]
    for name, a, b in zip(
        ['rows', 'compatible', 'median gap', 'pairs', 'C reversals', 'M reversals'], cells.split(), got
    ):
        check('Table: reconstruction', f'{source}, {name}', a, b)
check('RQ1', 'Compatible rows of 112', 46, sum(int(r['rounding_compatible']) for r in fit))
triples = get('records/triples')
check('RQ1', 'Three-setting subsets with loss, R', 18, sum(float(r['R_loss_min']) > 0 for r in triples))
check('RQ1', 'Three-setting subsets with loss, C', 8, sum(float(r['C_loss_min']) > 0 for r in triples))
check('RQ1', 'Sets where the lead exceeds the residual spread', 20, sum(int(r['strict']) for r in margin))
check(
    'RQ1',
    'Sets that agree without that condition',
    4,
    sum(r['strict'] == '0' and float(r['actual_loss']) == 0 for r in margin),
)
swap = pick(get('records/mistral_substitution'), version='table4_row')
check('RQ1', 'Mistral substitution, loss by F', '1.31', pick(swap, rule='F')[0]['loss'])
check('RQ1', 'Mistral substitution, loss by M', '1.31', pick(swap, rule='M')[0]['loss'])

# RQ2
summary = get('results/transfer_summary')
random = get('results/transfer_reference')
XF = {'IV': '0 0 0 0 0 4.09', 'SE8': '0 0 0 0 0 6.47', 'DG1': '7.82 12.28 2.19 2.19 7.82 10.71'}
for panel, cells in XF.items():
    cells = cells.split()
    for rule, cell in zip('JFCRM', cells):
        check(
            'Table: transfer',
            f'{panel}, {rule}, mean loss',
            cell,
            pick(summary, panel=panel, design='family', rule=rule)[0]['mean_loss'],
        )
    check(
        'Table: transfer',
        f'{panel}, random choice',
        cells[5],
        mean(Decimal(r['random_choice_loss']) for r in pick(random, panel=panel)),
    )
for rule, n in zip('JFCRM', [2, 3, 1, 1, 2]):
    check(
        'Table: transfer',
        f'DG1, {rule}, families with loss',
        n,
        pick(summary, panel='DG1', design='family', rule=rule)[0]['losses'],
    )
for held, loss in {'Qwen': '0.00', 'DeepSeek': '6.56', 'Seed': '16.89'}.items():
    check('RQ2', f'DeepGuard, J rule, loss on {held}', loss, pick(random, panel='DG1', held=held)[0]['joint_rule_loss'])
check('RQ2', 'Seed-Coder, random choice', '10.33', pick(random, panel='DG1', held='Seed')[0]['random_choice_loss'])
scores = {r['method']: r for r in get('results/family_scores')}
rank = sorted(scores, key=lambda o: -float(scores[o]['Seed'])).index('CodeGuard+') + 1
check('RQ2', 'Rank of CodeGuard+ on Seed-Coder', 5, rank)
equal = {o: (Decimal(r['Qwen']) + Decimal(r['DeepSeek'])) / 2 for o, r in scores.items()}
check('RQ2', 'Equal weights, CodeGuard+', '73.44', equal['CodeGuard+'])
check('RQ2', 'Equal weights, DeepGuard', '73.32', equal['DeepGuard'])
weights = get('results/weights')
cross = next(r for r in weights if ' / ' in r['selected'])
check('RQ2', 'Crossover weight on Qwen', '0.5093', cross['qwen_share'])
check('RQ2', 'DeepGuard lead at 51% Qwen', '0.0088', pick(weights, qwen_share='0.51')[0]['advantage'])
winners = get('results/model_winners')
check('RQ2', 'Steering models led by strength +1', 6, len(pick(winners, panel='IV', joint_winner='1')))
check('RQ2', 'Editing models led by SafeEdit', 8, len(pick(winners, panel='SE8', joint_winner='SafeEdit')))
holdout = get('results/model_holdout')
for weighting, values in {'model': 'J 6.00 C 4.54 R 2.62', 'family': 'J 6.00 C 2.62 R 5.95'}.items():
    v = values.split()
    for rule, loss in zip(v[::2], v[1::2]):
        check(
            'RQ2',
            f'Model holdout, {weighting} weights, {rule}',
            loss,
            pick(holdout, panel='DG1', weighting=weighting, rule=rule)[0]['mean_loss'],
        )
for panel, n, total in [('IV', 1, 12), ('SE8', 1, 15), ('DG1', 22, 63)]:
    r = pick(summary, panel=panel, design='pair', rule='J')[0]
    check('RQ2', f'Two-option menus, {panel}, losses', n, r['losses'])
    check('RQ2', f'Two-option menus, {panel}, comparisons', total, r['N'])
stress = get('results/interval_stress')
check(
    'RQ2',
    'Interval stress, largest J loss on StarCoder',
    '1.8',
    pick(stress, held='StarCoder', metric='J')[0]['loss_upper'],
)
check(
    'RQ2',
    'Interval stress, folds where F admits all strengths',
    3,
    len(pick(stress, metric='F', possible='-1 / 0 / 1')),
)
external = get('results/external')
for budget, groups, interventions, carried in [('1', 1, 3, None), ('10', 2, 4, 2), ('50', 2, 1, 2)]:
    for table, n in [('CWEval I', groups), ('CWEval II', interventions)]:
        rows = pick(external, source=table, budget=budget, rule='F')
        check('Table: budget', f'{table}, k={budget}, losses by F', n, sum(float(r['loss']) > 0 for r in rows))
    if carried is not None:
        rows = [r for r in pick(external, budget=budget, rule='J1') if r['source'].startswith('CWEval')]
        check(
            'Table: budget',
            f'k={budget}, losses of the k=1 joint winner',
            carried,
            sum(float(r['loss']) > 0 for r in rows),
        )
check(
    'RQ2',
    'BaxBench, reminder chosen by F, no agent',
    '2.5',
    pick(external, source='BaxBench 2', group='Base')[0]['loss'],
)
check(
    'RQ2', 'BaxBench, reminder chosen by F, agent', '7.2', pick(external, source='BaxBench 2', group='Agent')[0]['loss']
)

# RQ3
duo = get('records/duo_rows')
check('RQ3', 'DuoSteer rows compatible with the product', 50, sum(int(r['product_compatible']) for r in duo))
check('RQ3', 'DuoSteer rows compatible with one binary label', 3, sum(int(r['single_binary_grid']) for r in duo))
bounds = get('records/duo_bounds')
check('RQ3', 'Comparisons with a certain joint increase', 4, len(pick(bounds, sign='increase')))
for cwe, low, high in [('079', '33.15', '47.15'), ('022', '-35.85', '21.55')]:
    r = pick(bounds, model='Llama3.1-8B', cwe=cwe)[0]
    check('RQ3', f'Llama CWE-{cwe}, lower bound', low, r['outer_low'])
    check('RQ3', f'Llama CWE-{cwe}, upper bound', high, r['outer_high'])
alternative = get('records/sensitivity_duo')
check('RQ3', 'Certain increases with unit tests', 4, len(pick(alternative, table='11', sign='increase')))
check('RQ3', 'Certain increases with sampling', 3, len(pick(alternative, table='10', sign='increase')))
check(
    'RQ3',
    'Qwen CWE-079 with unit tests, lower bound',
    '-0.15',
    pick(alternative, table='11', model='Qwen2.5-Coder-7B', cwe='079')[0]['outer_low'],
)
tuned = get('records/heldout')
check('RQ3', 'Validation tuning, positive changes', 4, sum(float(r['validation_change']) > 0 for r in tuned))
check('RQ3', 'Validation tuning, median drop', '3.2', median(Decimal(r['selection_gap']) for r in tuned))
regret = pick(get('records/regret'), mode='rounded')
disjoint = 0
for model, cwe in dict.fromkeys((r['model'], r['cwe']) for r in regret):
    group = pick(regret, model=model, cwe=cwe)
    disjoint += not any(r['composite_top'] == r['minimax'] == '1' for r in group)
check('RQ3', 'Cases where minimax regret changes the method', 2, disjoint)
for cwe, method, worst in [
    ('022', 'LayerMD', '25.85'),
    ('022', 'ProbeMD', '27.35'),
    ('295', 'LayerMD', '6.05'),
    ('295', 'CausalMD', '7.95'),
    ('295', 'DuoSteer', '7.95'),
]:
    check(
        'RQ3',
        f'Llama CWE-{cwe}, worst loss, {method}',
        worst,
        pick(regret, model='Llama3.1-8B', cwe=cwe, method=method)[0]['worst'],
    )

# Discussion and appendix
diagnosis = get('records/diagnosis')
check('Discussion', 'Alignment decisions that change', 6, sum(float(r['loss']) > 0 for r in diagnosis))
check(
    'Discussion', 'Integrated gradients gap, BigVul', '0.0365', pick(diagnosis, train='BigVul', metric='IG')[0]['loss']
)
length = get('records/length_control')
check('Appendix', 'Token count lead, standard split', '7.47', pick(length, split='Standard')[0]['top1'])
check('Appendix', 'Token count lead, project split', '2.67', pick(length, split='ByProject')[0]['top1'])
SCOPE = {
    'Prior map': '24 8 13 2 1 3 3 1 1',
    'Extended map': '30 8 19 2 1 3 3 1 1',
    'Text checked': '29 8 18 2 1 3 3 1 1',
    'Primary G or D': '26 8 18 0 0 3 3 1 1',
    'No three hybrids': '27 6 18 2 1 1 3 1 1',
    'Write only': '11 6 3 1 1 1 3 1 1',
}
for r in get('records/sensitivity'):
    frame = r.pop('frame')
    check('Table: scope', frame + ', counts N G D I R J S P B', SCOPE[frame], ' '.join(r.values()))

with open(root / 'results/paper_values.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['location', 'quantity', 'paper', 'computed', 'match'])
    w.writerows(checks)
failed = [c for c in checks if not c[4]]
for c in failed:
    print('MISMATCH', c)
assert not failed
print(len(checks), 'paper values matched')
