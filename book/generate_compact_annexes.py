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
        return cells[1], 'CAS: ' + (cells[2] or '—')
    if annex == 'IV':
        identity = cells[1] + ('; CI/INCI: ' + cells[2] if cells[2] else '')
        identity += ('; CAS: ' + cells[3] if cells[3] else '')
        tail = ['Product/site', 'Maximum', 'Other', 'Warning']
        return identity, '; '.join(f'{label}: {v}' for label, v in zip(tail, cells[6:10]) if v)
    identity = cells[1] + ('; INCI: ' + cells[2] if cells[2] else '')
    identity += ('; CAS: ' + cells[3] if cells[3] else '')
    tail = ['Product/site', 'Maximum', 'Other', 'Warning']
    return identity, '; '.join(f'{label}: {v}' for label, v in zip(tail, cells[5:9]) if v)


def numbered_rows(table, annex):
    found = []
    required = 4 if annex == 'II' else 10 if annex == 'IV' else 9
    for tr in table.iter(NS + 'tr'):
        td = tr.findall(NS + 'td')
        cells = [plain(cell) for cell in td]
        if not cells or cells[0] in {'Reference number', 'Chemical name/INN', 'Chemical Name',
                                      'Chemical name/INN/XAN', 'a', 'Reference number Substance identification'}:
            continue
        if any(link.get('id', '').startswith('E') for link in tr.iter(NS + 'a')):
            continue
        label = cells[0]
        nums = re.findall(r'(?<!\d)\d{1,4}[a-z]?(?!\d)', label)
        if len(td) >= required and nums and len(cells) > 1 and cells[1]:
            ref = nums[-1]
            found.append((ref, *split_cells(cells, annex)))
            continue
        # EUR-Lex uses rowspans for multi-part restrictions and substance groups.
        # Preserve these dependent cells under the preceding reference.
        continuation = ' | '.join(x for x in cells if x)
        if found and continuation and not continuation.startswith(('▼', '►', '◄', 'a b c')):
            ref, identity, conditions = found[-1]
            found[-1] = (ref, identity, (conditions + ' Continuation: ' + continuation).strip())
    return found


def table_code(rows, annex):
    widths = ('10mm', '200mm', '62mm') if annex == 'II' else ('10mm', '118mm', '144mm')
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
    out = [r'\clearpage\newgeometry{left=8mm,right=8mm,top=9mm,bottom=9mm}',
           r'\begin{landscape}\begingroup\annexfont\fontsize{7}{8.25}\selectfont',
           r'\setlength{\parindent}{4mm}\setlength{\parskip}{1pt}\linespread{1.04}\selectfont']
    for key, node in annexes.items():
        out.append(r'\clearpage\section*{Annex ' + key + '}')
        out.append(r'\noindent\textit{Consolidated EU text of 18.05.2026; source: Regulation (EC) No 1223/2009. Editorial layout omits EC/EINECS identifiers; Annex IV colour descriptions are omitted. All other source fields and notes are retained.}\par')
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
            print('Annex', key, 'entries', len(rows))
            out.append(table_code(rows, key))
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
    out += [r'\endgroup\end{landscape}\restoregeometry']
    DEST.write_text('\n'.join(out) + '\n')


def ancestors(node, parents):
    parent = parents.get(node)
    while parent is not None:
        yield parent
        parent = parents.get(parent)


if __name__ == '__main__':
    main()
