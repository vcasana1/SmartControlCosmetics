#!/usr/bin/env python3
"""Reproduce the sample results and decisions in analytical atlas C.5–C.10."""

from decimal import Decimal as D


TRIGGER = D('10.0')  # mg/kg finished cosmetic
CREAM_CALIBRATION = (
    ('0.100', '0.222'), ('0.250', '0.518'), ('0.400', '0.820'),
    ('0.550', '1.118'), ('0.700', '1.422'), ('0.850', '1.720'),
    ('1.000', '2.020'),
)
PHENOXYETHANOL_CALIBRATION = (
    (10, 1020), (40, 4020), (60, 6020), (80, 8020), (100, 10020), (120, 12020),
)
# Response ratios, standard uncertainty terms, spike result and position checks.
CREAM_REPORTS = {
    'LR-F01-01': (('0.923', '0.937'), ('0.09', '0.12', '0.17', '0.10'),
                 '14.05', ('9.04', '9.12', '9.14')),
    'LR-F01-02': (('1.012', '1.028'), ('0.10', '0.15', '0.22', '0.09'),
                 '15.15', ('9.88', '10.02', '10.10')),
}
# Intercept, slope and two sample response ratios for each perfume component.
PERFUME_CALIBRATION = {
    'Linalool': ('0.010', '0.200', '0.8140', '0.8260'),
    'Limonene': ('0.012', '0.250', '0.8145', '0.8295'),
    'Neral': ('0.005', '1.000', '0.1100', '0.1120'),
    'Geranial': ('0.004', '1.200', '0.1984', '0.2032'),
    'Benzyl Salicylate': ('0.009', '0.300', '1.0140', '1.0320'),
}
# Standard uncertainty terms, spike level and spiked result in mg/kg.
PERFUME_REPORT = {
    'Linalool': (('3.00', '4.00', '7.00', '2.40'), '50', '453'),
    'Limonene': (('2.40', '3.00', '6.10', '1.90'), '50', '373'),
    'Citral': (('0.45', '0.55', '1.30', '0.20'), '10', '37.5'),
    'Benzyl Salicylate': (('2.40', '3.20', '6.00', '2.00'), '50', '386'),
}


def mean(values):
    return sum(values) / len(values)


def linear_fit(points):
    concentrations, responses = zip(*points)
    mean_concentration, mean_response = mean(concentrations), mean(responses)
    cross = sum((x - mean_concentration) * (y - mean_response) for x, y in points)
    square = sum((x - mean_concentration) ** 2 for x in concentrations)
    slope = cross / square
    return mean_response - slope * mean_concentration, slope


def quantify(responses, intercept, slope, volume_l, mass_kg):
    return tuple((response - intercept) / slope * volume_l / mass_kg for response in responses)


def cream_preparations():
    points = tuple((D(x), D(r)) for x, r in CREAM_CALIBRATION)
    intercept, slope = linear_fit(points)
    samples = {
        report: quantify(map(D, responses), intercept, slope, D('0.02000'), D('0.0010000'))
        for report, (responses, _, _, _) in CREAM_REPORTS.items()
    }
    return intercept, slope, samples


def perfume_preparations():
    aliquots = {}
    for ingredient, (intercept, slope, first, second) in PERFUME_CALIBRATION.items():
        aliquots[ingredient] = quantify((D(first), D(second)), D(intercept), D(slope),
                                       D('0.10000'), D('0.0010000'))
    aliquots['Citral'] = tuple(a + b for a, b in zip(aliquots['Neral'], aliquots['Geranial']))
    return aliquots


def combined_standard_uncertainty(terms):
    return sum(term ** 2 for term in terms).sqrt()


def declaration_decision(lower, upper):
    if upper <= TRIGGER:
        return 'SUPPORTS OMISSION'
    if lower > TRIGGER:
        return 'SUPPORTS DECLARATION'
    return 'INCONCLUSIVE'


def maximum_decision(lower, upper, maximum):
    if upper <= maximum:
        return 'CONFORMS TO MAXIMUM'
    if lower > maximum:
        return 'DOES NOT CONFORM TO MAXIMUM'
    return 'INCONCLUSIVE'


def print_result(name, aliquots, terms, spike, spiked, display_places, maximum=None):
    result = mean(aliquots)
    rpd = 100 * abs(aliquots[1] - aliquots[0]) / result
    recovery = 100 * (spiked - result) / spike
    u = combined_standard_uncertainty(terms)
    expanded = 2 * u
    lower, upper = result - expanded, result + expanded
    decision = (declaration_decision(lower, upper) if maximum is None
                else maximum_decision(lower, upper, maximum))
    print(f'{name}: aliquots {aliquots[0]:.3f}, {aliquots[1]:.3f}; '
          f'RPD {rpd:.2f}%; spike recovery {recovery:.1f}%')
    print(f'  Standard u {u:.5f}; expanded U {expanded:.5f}; '
          f'interval [{lower:.5f}, {upper:.5f}] mg/kg; {decision}')
    print(f'  Issued result {result:.{display_places}f} ± {expanded:.{display_places}f} mg/kg')


def main():
    intercept, slope, samples = cream_preparations()
    print(f'CAL-F01-08: intercept {intercept:.3f}; slope {slope:.3f}')
    for report, (_, terms, spiked, positions) in CREAM_REPORTS.items():
        print_result(report, samples[report], map(D, terms), D('5.00'), D(spiked), 1)
        positions = tuple(map(D, positions))
        print(f'  Fill-position spread: {max(positions) - min(positions):.2f} mg/kg')

    points = tuple((D(x), D(r)) for x, r in PHENOXYETHANOL_CALIBRATION)
    intercept, slope = linear_fit(points)
    aliquots = quantify((D(7880), D(7960)), intercept, slope, D('0.05000'), D('0.0005000'))
    print(f'\nCAL-PH-08: intercept {intercept:.0f}; slope {slope:.0f}')
    print_result('LR-F01-01 phenoxyethanol', aliquots, map(D, (45, 80, 60, 60)),
                 D(1000), D(8850), 0, maximum=D(10_000))

    screen_multiplier = D('0.10000') / D('0.0010000') * 5
    screen_lod, screen_loq = D('0.024') * screen_multiplier, D('0.080') * screen_multiplier
    screen_status = 'INSUFFICIENT LOQ' if screen_loq > TRIGGER else 'REVIEW BELOW-LOQ RULE'
    print(f'\nLR-P01-S01801: <{screen_loq:.0f} mg/kg; sample LOD {screen_lod:.0f}; '
          f'LOQ {screen_loq:.0f}; trigger {TRIGGER:.1f} mg/kg; {screen_status}')

    aliquots = perfume_preparations()
    print('\nLR-P01-01801: confirmatory sample')
    for ingredient, (terms, spike, spiked) in PERFUME_REPORT.items():
        print_result(ingredient, aliquots[ingredient], map(D, terms), D(spike), D(spiked), 0)
    print(f'  Citral fill-position spread: {D("27.4") - D("26.6"):.1f} mg/kg')


if __name__ == '__main__':
    main()
