#!/usr/bin/env python3
"""Reproduce the fictional F-01 dossier calculations with Python 3."""

from decimal import Decimal as D
from pathlib import Path
from runpy import run_path


BATCH_KG = D('25.000')
FRAGRANCE_PERCENT = D('0.50')
OMISSION_LIMIT = D('10.0')  # mg/kg in the finished cream
PEROXIDE_LIMIT = D('20')  # mmol/L in the upstream d-limonene substance
OTHER_SOURCES = D('0.10')  # upper bound in mg/kg of finished cream

FORMULA = {
    'Aqua': D('75.1'),
    'Caprylic/Capric Triglyceride': D('8.0'),
    'Glycerin': D('5.0'),
    'Cetearyl Alcohol': D('4.0'),
    'Glyceryl Stearate Citrate': D('3.0'),
    'Butyrospermum Parkii Butter': D('3.0'),
    'Phenoxyethanol': D('0.8'),
    'Parfum': FRAGRANCE_PERCENT,
    'Citric Acid': D('0.4'),
    'Tocopherol': D('0.2'),
}
FRAGRANCES = {
    'FR-17': (D('0.20'), D('0.80')),
    'FR-18': (D('0.24'), D('0.65')),
}
OTHER_DECLARABLES = {
    'Linalool': (D('0.30'), D('0.29'), D('0.31')),
    'Citral': (D('0.02'), D('0.018'), D('0.022')),
    'Benzyl Salicylate': (D('0.25'), D('0.24'), D('0.26')),
}

# Lot inputs follow the four lab and packaging records in A.11–A.13.
# Each row gives the fragrance, supplier band, finished test and U, upstream
# peroxide test and U, initial artwork, and whether rework was verified.
LOTS = {
    'A017-01 / L17-A': ('FR-17', '0.176', '0.184', '9.1', '0.5', '10', '2', 'ES-A', False),
    'A017-02 / L17-B': ('FR-17', '0.196', '0.204', '10.0', '0.6', '11', '2', 'ES-A', False),
    'B018-01 / L18-A': ('FR-18', '0.236', '0.244', '12.0', '0.5', '13', '2', 'ES-A', True),
    'B018-02 / L18-B': ('FR-18', '0.236', '0.244', '12.1', '0.5', '22', '1', 'ES-B', False),
}


def finished_concentration(percent):
    return FRAGRANCE_PERCENT * percent / 100 * 10_000


def supplier_interval(low, high):
    return finished_concentration(low), finished_concentration(high) + OTHER_SOURCES


def label_outcome(interval):
    low, high = interval
    if high <= OMISSION_LIMIT:
        return 'ES-A'
    if low > OMISSION_LIMIT:
        return 'ES-B'
    return None


def lot_action(label, peroxide_result, peroxide_uncertainty, artwork, rework, ifra_ok):
    if peroxide_result - peroxide_uncertainty >= PEROXIDE_LIMIT:
        return 'REJECT'
    if peroxide_result + peroxide_uncertainty >= PEROXIDE_LIMIT or not ifra_ok or label is None:
        return 'HOLD'
    if label == artwork:
        return f'RELEASE / {label}'
    if rework:
        return f'RELEASE AFTER REWORK / {label}'
    return 'HOLD FOR REWORK'


def main():
    print('F-01 formula and batch reconciliation')
    print(f'Formula total: {sum(FORMULA.values()):.2f}%')
    for ingredient, percent in FORMULA.items():
        print(f'  {ingredient}: {BATCH_KG * percent / 100:.3f} kg')
    print(f'PE-11 at 99.5% assay: {FORMULA["Phenoxyethanol"] * D("0.995"):.3f}% in the cream')
    filled, sampled, retained_loss = D('24.500'), D('0.300'), D('0.200')
    print(f'Reconciled batch: {filled + sampled + retained_loss:.3f} kg; yield: {100 * filled / BATCH_KG:.1f}%')
    print(f'Paired mean claim response: {sum((4, 5, 6, 6, 7, 8)) / D(6):.1f} units')

    print('\nExposure (mg/kg body weight/day) and applied-dose margins')
    dermal_noael = D(500) * 5 / 7
    for use, weight in ((D('1.0'), D(60)), (D('2.0'), D(50))):
        applied = use * 1_000 * FORMULA['Phenoxyethanol'] / 100 / weight
        absorbed = applied * D('0.85')
        fragrance = use * 1_000 * FRAGRANCE_PERCENT / 100 / weight
        print(f'  {use} g/day at {weight} kg: phenoxyethanol applied {applied:.5f}; '
              f'absorbed sensitivity {absorbed:.5f}; fragrance applied {fragrance:.5f}; '
              f'margin {dermal_noael / applied:,.1f}')

    print('\nNominal fragrance contributions (mg/kg) and lot-independent intervals')
    for name, (limonene, ceiling) in FRAGRANCES.items():
        carrier = 100 - limonene - sum(row[0] for row in OTHER_DECLARABLES.values())
        print(f'  {name}: carrier {finished_concentration(carrier):,.1f}; '
              f'limonene {finished_concentration(limonene):.1f}; '
              f'IFRA specimen ceiling {ceiling:.2f}%')
    for ingredient, (nominal, low, high) in OTHER_DECLARABLES.items():
        lower, upper = supplier_interval(low, high)
        print(f'  {ingredient}: nominal {finished_concentration(nominal):.1f}; '
              f'interval [{lower:.2f}, {upper:.2f}]')

    atlas = run_path(str(Path(__file__).with_name('analytical-atlas-calculations.py')))
    _, _, samples = atlas['cream_preparations']()
    reports = {'A017-01 / L17-A': 'LR-F01-01', 'A017-02 / L17-B': 'LR-F01-02'}
    print('\nLimonene lot checks and release (assuming the remaining gates in A.13)')
    for name, row in LOTS.items():
        fragrance, *values, artwork, rework = row
        low, high, measured, uncertainty, peroxide, peroxide_u = map(D, values)
        if report := reports.get(name):
            terms = atlas['CREAM_REPORTS'][report][1]
            measured = atlas['mean'](samples[report])
            uncertainty = 2 * atlas['combined_standard_uncertainty'](map(D, terms))
        calculated_bounds = supplier_interval(low, high)
        measured_bounds = measured - uncertainty, measured + uncertainty
        calculated_label = label_outcome(calculated_bounds)
        measured_label = label_outcome(measured_bounds)
        label = calculated_label if calculated_label == measured_label else None
        ifra_ok = FRAGRANCE_PERCENT <= FRAGRANCES[fragrance][1]
        action = lot_action(label, peroxide, peroxide_u, artwork, rework, ifra_ok)
        print(f'  {name}: supplier [{calculated_bounds[0]:.2f}, {calculated_bounds[1]:.2f}]; '
              f'lab [{measured_bounds[0]:.2f}, {measured_bounds[1]:.2f}] mg/kg; '
              f'peroxide [{peroxide - peroxide_u}, {peroxide + peroxide_u}] mmol/L; {action}')


if __name__ == '__main__':
    main()
