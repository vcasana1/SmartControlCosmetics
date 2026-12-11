#!/usr/bin/env python3
"""Reproduce the fictional P-01 dossier calculations with Python 3."""

from decimal import Decimal as D
from pathlib import Path
from runpy import run_path


BATCH_KG = D('20.000')
ALCOHOL_GRADE_PERCENT = D('78.00')
ETHANOL_IN_GRADE = D('0.96000')
WATER_IN_GRADE = D('0.03998')
DENATONIUM_IN_GRADE = D('0.00002')
OTHER_SOURCE_UPPER = D('0.50')  # mg/kg finished product, per declaration
LABEL_TRIGGER = D('10.0')  # mg/kg finished product
PEROXIDE_LIMIT = D('20')  # mmol/L in upstream d-limonene
PUMP_MIN, PUMP_MAX = D('0.070'), D('0.090')  # g/actuation

# Nominal fragrance dose and the approved dosing band, in mass percent.
FORMULAS = {
    'A': ('FR-17', D('15.00'), D('14.90'), D('15.10')),
    'T': ('FR-18', D('15.00'), D('15.00'), D('15.00')),
    'B': ('FR-18', D('13.50'), D('13.40'), D('13.60')),
}
IFRA_CEILINGS = {'FR-17': D('16.00'), 'FR-18': D('14.00')}
LIMONENE_NOMINAL = {'FR-17': D('0.20'), 'FR-18': D('0.24')}
LIMONENE_BANDS = {
    'L17-A': (D('0.176'), D('0.184')),
    'L18-A': (D('0.236'), D('0.244')),
    'L18-B': (D('0.236'), D('0.244')),
}
DECLARABLES = {
    'Linalool': (D('0.30'), D('0.29'), D('0.31')),
    'Limonene': None,
    'Citral': (D('0.02'), D('0.018'), D('0.022')),
    'Benzyl Salicylate': (D('0.25'), D('0.24'), D('0.26')),
}
PRODUCTION_LOTS = {
    'P017-01': ('A', 'L17-A', (450, 270, 30, 375), (20, 12, 3, 16), '0.079', '10', '2'),
    'P018-01': ('B', 'L18-A', (405, 324, 27, 338), (18, 15, 3, 15), '0.082', '13', '2'),
    'P018-02': ('B', 'L18-A', (411, 326, 28, 340), (18, 15, 3, 15), '0.102', '13', '2'),
    'P018-03': ('B', 'L18-B', (408, 321, 27, 337), (18, 15, 3, 15), '0.080', '22', '1'),
}
PUMP_UNCERTAINTY = D('0.004')
USES = (
    ('base', 6, D('0.080'), D(60), D('0.02')),
    ('higher', 12, D('0.090'), D(50), D('0.05')),
)
# Breathing-zone ethanol mass concentration and uncertainty in mg/m³ over
# the first minute and the following four minutes, with air rate in m³/min.
VAPOUR_SCREEN = (
    ('base', D('0.012'), (40, 8), (7, 2)),
    ('higher', D('0.014'), (86, 14), (16, 4)),
)


def analytical_bounds(value, uncertainty):
    return value - uncertainty, value + uncertainty


def supplier_bounds(low_dose, high_dose, low_concentrate, high_concentrate):
    return (100 * low_dose * low_concentrate,
            100 * high_dose * high_concentrate + OTHER_SOURCE_UPPER)


def constituent_bounds(formula, source_lot):
    _, _, dose_low, dose_high = FORMULAS[formula]
    return {
        ingredient: supplier_bounds(dose_low, dose_high, *(
            LIMONENE_BANDS[source_lot] if ingredient == 'Limonene' else values[1:]
        ))
        for ingredient, values in DECLARABLES.items()
    }


def declaration_matches(supplier_interval, lab_interval):
    supplier_low, supplier_high = supplier_interval
    lab_low, lab_high = lab_interval
    return (min(supplier_low, lab_low) > LABEL_TRIGGER
            and max(supplier_low, lab_low) <= min(supplier_high, lab_high))


def lot_action(formula, pump, peroxide, declarations_match):
    fragrance, _, _, high_dose = FORMULAS[formula]
    if formula == 'T':
        return 'HOLD / TRIAL ONLY'
    if peroxide[0] >= PEROXIDE_LIMIT:
        return 'REJECT / PEROXIDE'
    if peroxide[1] >= PEROXIDE_LIMIT:
        return 'HOLD / PEROXIDE'
    if high_dose > IFRA_CEILINGS[fragrance] or not declarations_match:
        return 'HOLD / FORMULA OR DECLARATION'
    if pump[0] < PUMP_MIN or pump[1] > PUMP_MAX:
        return 'HOLD / PUMP'
    return f'RELEASE / P-ES-{formula}'


def systemic_exposure(grams, concentration, weight, inhaled_fraction):
    emitted = grams * concentration / (1_000 * weight)
    dermal = emitted * (1 - inhaled_fraction) * D('0.105')
    inhalation = emitted * inhaled_fraction
    return dermal, inhalation


def main():
    print('P-01 formulas, denatured alcohol balance and Category 4 check')
    for version, (fragrance, dose, _, dose_high) in FORMULAS.items():
        water = 100 - ALCOHOL_GRADE_PERCENT - dose
        charges = tuple(BATCH_KG * pct / 100 for pct in (ALCOHOL_GRADE_PERCENT, dose, water))
        ethanol = ALCOHOL_GRADE_PERCENT * ETHANOL_IN_GRADE
        total_water = water + ALCOHOL_GRADE_PERCENT * WATER_IN_GRADE
        denatonium = ALCOHOL_GRADE_PERCENT * DENATONIUM_IN_GRADE * 10_000
        ceiling_margin = IFRA_CEILINGS[fragrance] - dose_high
        print(f'  {version} / {fragrance}: {charges[0]:.3f}, {charges[1]:.3f}, {charges[2]:.3f} kg; '
              f'ethanol {ethanol:.3f}%; water {total_water:.5f}%; denatonium {denatonium:.1f} mg/kg; '
              f'IFRA margin at upper dose {ceiling_margin:+.2f} percentage points')
        nominal = [100 * dose * (LIMONENE_NOMINAL[fragrance] if value is None else value[0])
                   for value in DECLARABLES.values()]
        print('    nominal mg/kg (Linalool, Limonene, Citral, Benzyl Salicylate): '
              + ', '.join(f'{value:.1f}' for value in nominal))
        carrier = dose - sum(nominal) / 10_000
        total = ethanol + total_water + denatonium / 10_000 + carrier + sum(nominal) / 10_000
        print(f'    nominal Triethyl Citrate {carrier:.5f}%; expanded formula total {total:.2f}%')
    filled, sampled, loss = D('19.600'), D('0.250'), D('0.150')
    print(f'B batch reconciliation: {filled + sampled + loss:.3f} kg; yield {100 * filled / BATCH_KG:.1f}%')

    print('\nExposure (mg/kg body weight/day) and Benzyl Salicylate margin')
    for formula, source_lot in (('A', 'L17-A'), ('B', 'L18-A')):
        concentration = constituent_bounds(formula, source_lot)['Benzyl Salicylate'][1]
        for scenario, actuations, each, weight, inhaled in USES:
            grams = actuations * each
            ethanol = grams * ALCOHOL_GRADE_PERCENT * ETHANOL_IN_GRADE / 100
            dermal, breathing = systemic_exposure(grams, concentration, weight, inhaled)
            total = dermal + breathing
            print(f'  {formula}, {scenario}, {concentration:.2f} mg/kg: {grams:.3f} g perfume/day; '
                  f'{ethanol:.6f} g ethanol emitted/day; dermal {dermal:.8f}; '
                  f'inhalation {breathing:.8f}; total {total:.8f}; margin {D(123) / total:,.0f}')
    for scenario, air_rate, first, following in VAPOUR_SCREEN:
        mass = air_rate * (sum(first) + 4 * sum(following))
        print(f'  {scenario}, five-minute ethanol vapour screen: upper inhaled mass {mass:.3f} mg')

    atlas = run_path(str(Path(__file__).with_name('analytical-atlas-calculations.py')))
    samples = atlas['perfume_preparations']()
    print('\nLot checks (assuming the remaining release gates in A.20)')
    for name in ('P017-01', 'P018-T', 'P018-01', 'P018-02', 'P018-03'):
        if name == 'P018-T':
            print(f'  {name}: 15.00% vs 14.00%; {lot_action("T", None, None, False)}')
            continue
        formula, source_lot, results, uncertainties, pump_result, pv, pv_u = PRODUCTION_LOTS[name]
        calculated = constituent_bounds(formula, source_lot)
        measured = dict(zip(DECLARABLES, (analytical_bounds(D(x), D(u))
                                         for x, u in zip(results, uncertainties))))
        if name == 'P018-01':
            for ingredient, (terms, _, _) in atlas['PERFUME_REPORT'].items():
                result = atlas['mean'](samples[ingredient])
                uncertainty = 2 * atlas['combined_standard_uncertainty'](map(D, terms))
                measured[ingredient] = analytical_bounds(result, uncertainty)
        declarations_match = all(declaration_matches(calculated[key], measured[key]) for key in DECLARABLES)
        pump = analytical_bounds(D(pump_result), PUMP_UNCERTAINTY)
        peroxide = analytical_bounds(D(pv), D(pv_u))
        for ingredient, (low, high) in calculated.items():
            lab_low, lab_high = measured[ingredient]
            print(f'  {name}, {ingredient}: supplier [{low:.2f}, {high:.2f}], '
                  f'lab [{lab_low:.2f}, {lab_high:.2f}] mg/kg')
        print(f'  {name}: pump [{pump[0]}, {pump[1]}] g/actuation; peroxide [{peroxide[0]}, {peroxide[1]}] mmol/L; '
              f'{lot_action(formula, pump, peroxide, declarations_match)}')


if __name__ == '__main__':
    main()
