#!/usr/bin/env python3
"""Reproduce the commercial reference calculations in casebook sections E.2–E.3."""
from decimal import Decimal as D

# Published composition percentages from Frater Perfumes Ltd., ROS-AL.
ROSE_TAIF = {
    'Benzyl Alcohol': D('0.0478'),
    'Beta-Caryophyllene': D('0.0186'),
    'Citral': D('0.236'),
    'Eugenol': D('0.2836'),
    'Limonene': D('0.0053'),
    'Linalool': D('0.1686'),
    'Pinene': D('0.0358'),
}
CREAM_DOSE = D('0.25')
PERFUME_DOSE = D('13.50')
LEAVE_ON_TRIGGER = D('10')


def mg_per_kg(dose_percent, concentrate_percent):
    return 100 * dose_percent * concentrate_percent


def main():
    print('Rose Taïf 910203, ROS-AL (no other sources assumed)')
    print('Allergen | concentrate % | cream mg/kg | perfume mg/kg | cream > 10 | perfume > 10')
    for name, concentration in ROSE_TAIF.items():
        cream = mg_per_kg(CREAM_DOSE, concentration)
        perfume = mg_per_kg(PERFUME_DOSE, concentration)
        print(f'{name} | {concentration} | {cream.normalize():f} | {perfume.normalize():f}'
              f' | {cream > LEAVE_ON_TRIGGER} | {perfume > LEAVE_ON_TRIGGER}')

    print('\nUse-level comparisons with supplier IFRA certificates')
    comparisons = (
        ('Rose Taïf 5B, cream target', D('0.50'), D('0.28')),
        ('Rose Taïf 5B, teaching calculation', CREAM_DOSE, D('0.28')),
        ('Rose Taïf 4, perfume target A/T', D('15.00'), D('14.76')),
        ('Rose Taïf 4, perfume target B', PERFUME_DOSE, D('14.76')),
        ('Jasmin 1109 4, perfume target A/T', D('15.00'), D('2.50')),
        ('Jasmin 1109 4, perfume target B', PERFUME_DOSE, D('2.50')),
    )
    for name, dose, maximum in comparisons:
        result = 'within published maximum' if dose <= maximum else 'above published maximum'
        print(f'{name} | {dose}% | {maximum}% | {result}')

    print('\nSelected real declaration values at 0.50% fragrance')
    declarations = (
        ('JAS-AL Beta-Caryophyllene', D('0.2244')),
        ('AMB-AL Limonene', D('1.49')),
        ('AMB-AL Linalool', D('5.36')),
    )
    for name, concentration in declarations:
        print(f'{name} | {mg_per_kg(D("0.50"), concentration).normalize():f} mg/kg')
    headroom = LEAVE_ON_TRIGGER - mg_per_kg(PERFUME_DOSE, ROSE_TAIF['Limonene'])
    print(f'Rose Taïf perfume, Limonene headroom to threshold equality | {headroom.normalize():f} mg/kg')


if __name__ == '__main__':
    main()
