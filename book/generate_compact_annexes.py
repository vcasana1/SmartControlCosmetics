#!/usr/bin/env python3
"""Typeset the operative annex tables from the archived EUR-Lex consolidation."""

from pathlib import Path
from xml.etree import ElementTree as ET
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'laws/eu/en/cosmetics/02009R1223-20260518.xhtml'
DEST = Path(__file__).with_name('ANNEXES-II-X-compact.tex')
NS = '{http://www.w3.org/1999/xhtml}'
REVISION = re.compile(r'[▼►]\s*[MBC]\d*|◄')
ESC = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
       '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
       '^': r'\textasciicircum{}'}


def plain(node):
    text = ' '.join(''.join(node.itertext()).split())
    return ' '.join(REVISION.sub('', text).split())


def tex(text):
    return ''.join(ESC.get(c, c) for c in text)


def identifier(value):
    return value.strip() not in {'', '—', '–', '-', 'N/A'}


CAS = re.compile(r'(?<!\d)\d{2,7}-\d{2}-\d(?!\d)')
EC = re.compile(r'(?<!\d)\d{3}-\d{3}-\d(?!\d)')


def cas_identifier(value):
    return bool(CAS.search(value))


def cas_field(value):
    return ' '.join(EC.sub('', value).split())


def chunks(value, size=360):
    if not value:
        return ['']
    words = value.split(' ')
    out, current = [], ''
    for word in words:
        if current and len(current) + len(word) + 1 > size:
            out.append(current)
            current = word
        else:
            current = (current + ' ' + word).strip()
    out.append(current)
    return out


def split_cells(cells, annex):
    # Source columns are recorded in the accompanying method note.
    if annex == 'II':
        value = cas_field(cells[2])
        return cells[1], 'CAS: ' + value if cas_identifier(value) else ''
    if annex == 'IV':
        identity = cells[1] + ('; CI/INCI: ' + cells[2] if identifier(cells[2]) else '')
        value = cas_field(cells[3])
        identity += ('; CAS: ' + value if cas_identifier(value) else '')
        if not cas_identifier(value) and identifier(cells[2]):
            identity += '; identifier: CI ' + cells[2]
        tail = ['Product/site', 'Maximum', 'Other', 'Warning']
        return identity, '; '.join(f'{label}: {v}' for label, v in zip(tail, cells[6:10]) if v)
    identity = cells[1] + ('; INCI: ' + cells[2] if identifier(cells[2]) else '')
    value = cas_field(cells[3])
    identity += ('; CAS: ' + value if cas_identifier(value) else '')
    tail = ['Product/site', 'Maximum', 'Other', 'Warning']
    return identity, '; '.join(f'{label}: {v}' for label, v in zip(tail, cells[5:9]) if v)


def numbered_rows(table, annex):
    found = []
    total = 4 if annex == 'II' else 10 if annex == 'IV' else 9
    active = {}
    for tr in table.find(NS + 'tbody').findall(NS + 'tr'):
        aligned, occupied, new_spans, col = {}, set(active), {}, 0
        for cell in tr.findall(NS + 'td'):
            while col in occupied:
                col += 1
            width = int(cell.get('colspan', '1'))
            height = int(cell.get('rowspan', '1'))
            aligned[col] = plain(cell)
            for index in range(col, col + width):
                occupied.add(index)
                if height > 1:
                    new_spans[index] = height - 1
            col += width
        active = {index: remaining - 1 for index, remaining in active.items() if remaining > 1}
        active.update(new_spans)
        first = aligned.get(0, '')
        if not aligned or first in {'Reference number', 'Chemical name/INN', 'Chemical Name',
                                    'Chemical name/INN/XAN', 'a'}:
            continue
        if any(link.get('id', '').startswith('E') for link in tr.iter(NS + 'a')):
            continue
        nums = re.findall(r'(?<!\d)\d{1,4}[a-z]?(?!\d)', first)
        if nums and aligned.get(1):
            ref = nums[-1]
            cells = [aligned.get(i, '') for i in range(total)]
            found.append((ref, *split_cells(cells, annex)))
            continue
        if not found or first.startswith(('▼', '►', '◄')):
            continue
        ref, identity, conditions = found[-1]
        identity_parts, condition_parts = [], []
        for index, value in aligned.items():
            if not value or index == 0 or index == 4 or (annex == 'IV' and index == 5):
                continue
            if re.fullmatch(r'[—–-](?:\s*\[\d+\])?', value):
                continue
            if EC.search(value) and re.fullmatch(r'[\d\s\[\]()/,;.-]+', value):
                continue
            if index != (2 if annex == 'II' else 3) and cas_identifier(value) and re.fullmatch(r'[\d\s\[\]()/,;.-]+', value):
                condition_parts.append('CAS: ' + cas_field(value))
                continue
            if index == 1:
                identity_parts.append(value)
            elif index == 2 and annex != 'II':
                identity_parts.append(('CI/INCI: ' if annex == 'IV' else 'INCI: ') + value)
            elif index == (2 if annex == 'II' else 3):
                value = cas_field(value)
                condition_parts.append('CAS: ' + value if cas_identifier(value) else 'CAS: not assigned in annex')
            else:
                labels = ({5: 'Product/site', 6: 'Maximum', 7: 'Other', 8: 'Warning'}
                          if annex != 'IV' else {6: 'Product/site', 7: 'Maximum', 8: 'Other', 9: 'Warning'})
                condition_parts.append(labels.get(index, 'Additional condition') + ': ' + value)
        if identity_parts or condition_parts:
            found[-1] = (ref, identity + ('; ' + '; '.join(identity_parts) if identity_parts else ''),
                         conditions + ('; ' + '; '.join(condition_parts) if condition_parts else ''))
    return found


def table_code(rows, annex):
    widths = ('10mm', '116mm', '55mm') if annex == 'II' else ('10mm', '80mm', '91mm')
    out = [r'\begingroup\annexfont\fontsize{7}{8.25}\selectfont\sloppy',
           r'\setlength{\tabcolsep}{1.2mm}\renewcommand{\arraystretch}{1.07}',
           r'\setlength{\LTpre}{2pt}\setlength{\LTpost}{2pt}',
           r'\begin{longtable}{@{}>{\raggedright\arraybackslash}p{' + widths[0] +
           r'}>{\raggedright\arraybackslash}p{' + widths[1] +
           r'}>{\raggedright\arraybackslash}p{' + widths[2] + r'}@{}}',
           r'\hline\textbf{No.}&\textbf{Substance identification}&\textbf{' +
           ('CAS number' if annex == 'II' else 'Conditions and warnings') +
           r'}\\\hline\endfirsthead',
           r'\hline\textbf{No.}&\textbf{Substance identification}&\textbf{' +
           ('CAS number' if annex == 'II' else 'Conditions and warnings') +
           r'}\\\hline\endhead']
    for number, identity, conditions in rows:
        left, right = chunks(identity), chunks(conditions)
        for i in range(max(len(left), len(right))):
            ref = number if i == 0 else number + ' cont.'
            a = left[i] if i < len(left) else ''
            b = right[i] if i < len(right) else ''
            out.append(tex(ref) + ' & ' + tex(a) + ' & ' + tex(b) + r'\\')
    out += [r'\hline\end{longtable}\endgroup']
    return '\n'.join(out)


def main():
    root = ET.parse(SOURCE).getroot()
    annexes = {key: root.find('.//*[@id="anx_' + key + '"]')
               for key in ('II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X')}
    assert all(value is not None for value in annexes.values())
    out = [r'\clearpage\newgeometry{left=10mm,right=10mm,top=12mm,bottom=12mm}',
           r'\begingroup\annexfont\fontsize{7}{8.4}\selectfont',
           r'\setlength{\parindent}{4mm}\setlength{\parskip}{1pt}\linespread{1.04}\selectfont']
    for key, node in annexes.items():
        out.append(r'\clearpage\section*{Annex ' + key + '}')
        out.append(r'\noindent\textit{Consolidated EU text of 18.05.2026; source: Regulation (EC) No 1223/2009. Portrait editorial layout omits EC/EINECS identifiers and Annex IV colour descriptions. CAS is given where the legal entry supplies it; a CI number is a different identifier. Legal groups without a unique CAS are listed separately.}\par')
        main_table = max(node.iter(NS + 'table'), key=lambda t: len(list(t.iter(NS + 'tr'))), default=None)
        if key in {'II', 'III', 'IV', 'V', 'VI'}:
            assert main_table is not None
            if key == 'V':
                for table in node.iter(NS + 'table'):
                    if table is main_table:
                        continue
                    for tr in table.iter(NS + 'tr'):
                        cells = [plain(td) for td in tr.findall(NS + 'td')]
                        if cells:
                            out.append(tex(' '.join(cells)) + r'\par')
            rows = numbered_rows(main_table, key)
            placeholders = [row for row in rows if re.fullmatch(r'Moved or deleted', row[1], re.I)]
            substantive = [row for row in rows if row not in placeholders]
            if key == 'II':
                coded = [row for row in substantive if row[2].startswith('CAS: ')]
                uncoded = [row for row in substantive if not row[2].startswith('CAS: ')]
            elif key == 'III':
                coded = [row for row in substantive if '; CAS: ' in row[1]]
                uncoded = [row for row in substantive if '; CAS: ' not in row[1]]
            elif key == 'IV':
                coded = [row for row in substantive if '; CAS: ' in row[1] or '; identifier: CI ' in row[1]]
                uncoded = [row for row in substantive if row not in coded]
            else:
                coded = [row for row in substantive if '; CAS: ' in row[1]]
                uncoded = [row for row in substantive if row not in coded]
            print('Annex', key, 'substantive', len(substantive), 'coded', len(coded),
                  'without CAS/CI', len(uncoded), 'deleted', len(placeholders))
            out.append(table_code(coded, key))
            if uncoded:
                out.append(r'\subsection*{Legal entries without an individual CAS or CI identifier}')
                out.append(r'\noindent These entries remain legally relevant. The consolidated text does not assign a unique CAS or CI number; no identifier has been invented.\par')
                for number, identity, conditions in uncoded:
                    out.append(r'\textbf{' + tex(number) + '} ' + tex(identity) +
                               ('; ' + tex(conditions) if conditions else '') + r'\par')
            if placeholders:
                out.append(r'\subsection*{Non-operative reference numbers in the consolidated table}')
                out.append(tex(', '.join(row[0] for row in placeholders)) +
                           ' are marked ``Moved or deleted'' in the source and are not counted as current prohibited substances.' + r'\par')
        else:
            for table in node.iter(NS + 'table'):
                for tr in table.iter(NS + 'tr'):
                    cells = [plain(td) for td in tr.findall(NS + 'td')]
                    if cells:
                        out.append(tex(' | '.join(cells)) + r'\par')
        # Preserve text outside the tables, including all numbered legal notes.
        parents = {child: parent for parent in node.iter() for child in parent}
        for p in node.iter(NS + 'p'):
            if any(parent.tag == NS + 'table' for parent in ancestors(p, parents)):
                continue
            value = plain(p)
            if value and not value.startswith(('ANNEX ', 'LIST OF SUBSTANCES')):
                out.append(tex(value) + r'\par')
        if key in {'II', 'III', 'IV', 'V', 'VI'}:
            # Footnotes are inside a full-width table cell in the EUR-Lex XHTML.
            for link in node.iter(NS + 'a'):
                if link.get('id', '').startswith('E'):
                    parent = parents.get(link)
                    while parent is not None and parent.tag != NS + 'div':
                        parent = parents.get(parent)
                    if parent is not None:
                        out.append(tex(plain(parent)) + r'\par')
    out += [r'\endgroup\restoregeometry']
    DEST.write_text('\n'.join(out) + '\n')


def ancestors(node, parents):
    parent = parents.get(node)
    while parent is not None:
        yield parent
        parent = parents.get(parent)


if __name__ == '__main__':
    main()
