#!/usr/bin/env python3
"""Build the LaTeX book and refresh the bibliography's cited-page links."""

from collections import defaultdict
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

BOOK = Path(__file__).resolve().parent
ROOT = BOOK.parent
TEX = BOOK / 'Smart-Control-of-Cosmetics.tex'
PDF = ROOT / 'output' / 'pdf' / 'Smart-Control-of-Cosmetics.pdf'
BIBLIOGRAPHY = BOOK / 'BIBLIOGRAPHY.md'
COMMISSION_APPENDIX = 'APPENDIX-COMMISSION-DOCUMENTS.md'
CITE = re.compile(r'\[\[(\d+)\]\]\(BIBLIOGRAPHY\.md#ref-\1\)')
FACSIMILE = re.compile(r'\[PDF facsimile · ([^\]]+)\]\(([^()]+\.pdf)\)')
REFERENCE = re.compile(r'^(\d+)\. <a id="ref-\1" name="ref-\1"></a>(.+)$', re.M)
PAGE_SUFFIX = re.compile(r' (?=\*Cited in pg\.\*).*$', re.M)
PUBLIC_REPOSITORY = 'https://github.com/vcasana1/SmartControlCosmetics/blob/main/'
CITATION_KEYS = [
    'EuropeanParliamentCouncil2009',
    'EuropeanCommission2013SafetyReport',
    'OPSS2026',
    'Spain2018',
    'Netherlands2011',
    'GreatBritain2026',
    'CouncilParliament2026OmnibusVI',
    'EuropeanCommission2023Fragrance',
    'EuropeanCommission2013Claims',
    'EuropeanParliamentCouncil2005',
    'EuropeanParliamentCouncil2008',
    'EuropeanParliamentCouncil2006',
    'ECHA2026',
    'IFRA2026',
    'SmartControlCosmetics2026Archive',
    'SmartControlCosmetics2026Guidance',
    'WorkingGroupCosmeticProducts2025',
    'Colena2015',
    'JointCommittee2023',
    'EuropeanCommission2026Annexes909',
    'SCCS2023',
    'EuropeanCommission2026CPNPArticle13',
    'OPSS2020SCPN',
    'OPSS2026FrameFormulations',
    'IFRA2023Guidance',
    'IFRA2026ConsultationLetter',
    'EuropeanParliamentCouncil2001',
    'M2Beaute2022',
    'Kreussler2012',
    'EuropeanParliamentCouncil2017',
    'EuropeanCommission2022AnnexXVI',
    'MDCG2023',
    'EuropeanParliamentCouncil2012Biocides',
    'EuropeanCommission2020',
    'EuropeanCommission2022BlueGuide',
    'EuropeanParliamentCouncil2019',
    'EuropeanCommission2022Nanomaterial',
    'Spain2015',
    'AEMPS2026',
    'NVWA2026',
    'MHRA2026',
    'Council1987',
    'EuropeanParliamentCouncil2023GPSR',
    'GetFresh2022',
    'EuropeanCommission2025GPSR',
    'EuropeanCommission2011GMP',
    'ISO2007',
    'AEMPS2026ActivityDeclaration',
    'UnitedKingdom1989',
    'FEBEA2018',
    'EuropeanParliamentCouncil2004GLP',
    'ISO2018Stability',
    'ISO2026MicrobiologicalLimits',
    'ISO2019AntimicrobialProtection',
    'SCCS2023Nanomaterials',
    'WorkingGroupCosmeticClaims2017',
    'EuropeanFederationCosmeticIngredients2016',
    'EuropeanCommission2024CPNPArticle16',
    'UKGovernment2025EM531',
    'EuropeanCommission2025CMR',
    'EuropeanCommission2026CMR',
    'EuropeanCommission2024Nanomaterials',
    'EuropeanCommission2023Microparticles',
    'AEMPS2026Note23',
    'UnitedKingdom2026SI23',
    'UnitedKingdom2026SI109',
    'UnitedKingdomMicrobeads',
    'CouncilDraftAnnexes2026',
    'IFRACodeAndCertificate',
    'IFRAHistoricalArchive',
    'IFRA2023Notification',
    'IFRA2023CompleteStandards',
    'IFRA2026ConsultationAnnouncements',
    'EuropeanCommission2008TestMethods',
    'Symrise2023EthylhexylSalicylate',
    'Symrise2023Homosalate',
    'CrueltyFreeEurope2024Orders',
    'EuropeanCommission2013TestingBan',
    'EuropeanCommission2023CrueltyFree',
    'EuropeanCommission2026Roadmap',
    'HomeOffice2026ScientificProcedures',
    'AM2020CosmeticsLabelling',
    'EuropeanCommission2016ProductClaims',
    'EuropeanCommission2006Sunscreen',
    'EuropeanParliamentCouncil2024EmpoweringConsumers',
    'CMA2025UnfairPractices',
    'EuropeanCommission2026CosmeticsSurveillance',
    'AEMPS2026SurveillanceReport',
    'AEMPS2025Cosmetovigilance',
    'NVWA2024Intervention',
    'OPSS2024SUE',
    'EuropeanParliamentCouncil2016GDPR',
    'UnitedKingdom2013Enforcement',
    'EuropeanCommission2024SafetyGate',
    'EuropeanCommission2024RecallTemplate',
    'OPSS2026BusinessNotifications',
    'OPSS2026MicellarRecall',
    'EuropeanCommissionICSMS',
    'EuropeanParliamentCouncil2011Comitology',
    'EuropeanCommissionCosmeticsContacts',
    'SpanishDutch2026AuthorityContacts',
    'EuropeanCommission2019AlternativesReport',
    'EuropeanParliamentCouncil2012Standardisation',
    'UnitedKingdom2021DesignatedCosmeticsStandards',
    'Spain2015CosmeticsPenalties',
    'NetherlandsCosmeticsFines',
    'CommissionTopicTopics',
    'CommissionTopicOverviewguides',
    'CommissionTopicEndocrine',
    'CommissionTopicEndocrinereview',
    'CommissionTopicEndocrinecall',
    'CommissionTopicReg996',
    'CommissionTopicReg1176',
    'CommissionTopicHair',
    'CommissionTopicHairhistory',
    'CommissionTopicSunscreen',
    'CommissionTopicSunbackground',
    'CommissionTopicSuniso',
    'CommissionTopicNano',
    'CommissionTopicNanoreport',
    'CommissionTopicNanodocs',
    'CommissionTopicCmr',
    'CommissionTopicEchaCLH',
    'CommissionTopicCmrguides',
    'CommissionTopicTpoqa',
    'CommissionTopicFragrance',
    'CommissionTopicBorderline',
    'CommissionTopicBorderguides',
    'CommissionTopicPreservatives',
    'CommissionTopicPresdocs',
    'CommissionTopicReg1181',
    'CommissionTopicLegislation',
    'CommissionTopicScientific',
    'CommissionTopicSccsregister',
    'CommissionTopicOecdtest',
    'CommissionTopicMethodvolume',
    'AnalyticalHarmonised',
    'EDQMCosmeticAnalyticalMethods',
    'AnalyticalFragranceEN',
    'ISOCosmeticsMicrobiologyExamination',
    'EDQMStateGeneralLaboratoryCosmetics',
    'ISODentistryBleaching2026',
    'EDQMPolarNitrosamines2020',
    'AnalyticalIso21392',
    'ISOMercury23821',
    'ISODentifricesAndFluorideTests',
    'AnalyticalValidation',
    'EDQMSkinWhiteningSurveillance2024',
    'AnalyticalIso17025',
    'AnalyticalSampling',
    'AnalyticalIso12787',
    'ISOAccuracyProfile22176',
    'AnalyticalUncertainty',
    'AnalyticalSecondamend',
    'AnalyticalSecond',
    'SCCSDHHB2025',
    'AnalyticalFirst',
    'AnalyticalThird',
    'AnalyticalFourth',
    'AnalyticalFifth',
    'AnalyticalSixth',
    'AnalyticalSeventh',
    'AnalyticalFirstamend',
    'Council1976CosmeticsDirective',
    'EURlexCosmeticRegulationRelations',
    'EURlexCosmeticDirectiveRelations',
    'EchaAppealsRegistry',
    'EchaDossierDecisions',
    'Court62021CJ0004',
    'Court62023CJ0088',
    'Court62025CJ0435',
    'Court61981CJ0094',
    'Court61987CO0352',
    'Court61988CJ0150',
    'Court61988CJ0369',
    'Court61989CJ0060',
    'Court61989CJ0112',
    'Court61990CJ0029',
    'Court61991CJ0212',
    'Court61991CJ0246',
    'Court61992CJ0315',
    'Court61996TJ0199',
    'Court61998CJ0352',
    'Court61997CJ0077',
    'Court61998CJ0220',
    'Court61999CJ0169',
    'Court62000CJ0365',
    'Court62001CJ0099',
    'Court62003TO0196',
    'Court62003CJ0244',
    'Court62005CO0113',
    'Court62006CJ0257',
    'Court62017TO0125',
    'Court62017CO0565',
    'Court62017TJ0125',
    'Court62019TO0176',
    'Court62019TJ0176',
    'Court62020TO0655',
    'Court62020TO0656',
    'Court62020TO0663',
    'Court62020TO0664',
    'Court62021CO0281',
    'Court62021CO0282',
    'Court62018TJ0519',
    'Court62021CJ0559',
    'EchaSEVoctocrylene20140911',
    'EchaA0132014',
    'EchaSEVoctocrylene20220628',
    'EchaCoRAPOctocrylene',
    'EchaA0112014',
    'REACHNanoforms2018',
    'EchaSEVBHT20241216',
    'echaA0182014',
    'echaA0132016',
    'echaA0092016',
    'EchaClimbRecord',
    'echaA0092016intervention1',
    'echaA0092016intervention2',
    'echaA0092016intervention3',
    'echaA0042017',
    'EchaUvasorbNews',
    'echaA0092018',
    'EchaSymriseNews',
    'echaA0102018',
    'echaED612018',
    'echaSEVclimbazole20160630',
    'Court61979CJ0099',
    'Court61980CJ0031',
    'Court61991TJ0019',
    'Court61992TJ0019',
    'Court61992TJ0087',
    'Court61992TJ0088',
    'Court61995CJ0337',
    'Court61999CJ0414',
    'Court61996CJ0306',
    'Court61997CJ0070',
    'Court62007CJ0487',
    'Court62009CJ0127',
    'Court62009CJ0324',
    'Court62009CJ0439',
    'Court62016CJ0230',
    'Court62021CJ0355',
    'Court62010CJ0215',
    'Court62020TJ0279',
    'Court62023CJ0071',
    'Court62025TO0156',
    'Court62025TO0158',
    'Court62025TO0169',
    'Court62018TJ0226',
    'Court62021CJ0558',
    'French06D04',
    'French14D19',
    'Merger5068',
    'EC40826Release',
    'CMA51257',
    'EPOSunscreen',
    'ASABeiersdorf',
    'EPOT2322',
    'PuigSpain',
    'OccitaneFirstInstance',
    'OccitaneBordeaux',
    'French07D03',
    'YvesRocher126',
    'RitualsEUIPO',
    'Oriflame74',
    'Lush181',
    'Boots2024',
    'Boots2026',
    'Coty567',
    'Merger7726',
    'ASACoty',
    'Merger8138',
    'French142019',
    'French142023',
    'French062012',
    'French062015',
    'PuigSpainCNMC',
    'EC40826Registry',
    'CMA51257Release',
    'EC40882',
    'Symrise263',
    'Merger10841',
    'Merger8981',
    'Merger4507',
    'EPORobertet',
    'LuctaReport',
    'SaphirAlicante',
    'SaphirSupreme',
    'YodeymaAlicante',
    'DruniArenal',
    'DruniNotice',
    'CotyBoxes2020',
    'CotyBoxes2021',
    'CotyBoxes2023',
    'CotyBottle2025',
    'GlissKur',
    'AtopiCare',
    'AlpecinDMG',
    'French19D20',
    'DeClaims',
    'DeCBD',
    'ItLilial',
    'FrGreen',
    'NlBleachFirst',
    'NlBleachAppeal',
    'BeSeizure',
    'EsConsult',
    'PtDye',
    'UkCFI',
    'PlGel',
    'PlGel2',
    'AtClaims',
    'ChZug',
    'ChFederal',
    'CzNotino',
    'CzPigments',
    'SkJamieson',
    'HuLoreal',
    'SeAkzente',
    'FiCreed',
    'NoCourt',
    'NoLabels',
    'SiReturn',
    'RoOintment',
    'Bg3020',
    'CyWellaReport',
    'CyWella',
    'GrAxe',
    'SCCS2016Phenoxyethanol',
    'SCCS2023BenzylSalicylate',
    'EuropeanCommissionNaturalOrganic2012',
    'ICCRPreservativesFAQ2016',
    'ECHairDyesStrategy2003',
    'ECSunscreenConsultation2006',
    'ECNanomaterialCatalogueV2',
    'ECNanomaterialCatalogueNote',
    'ECCMROverallExposure',
    'ECLeaveOnHandGels2020',
    'ECPreservativesInfographicEN',
    'ECPreservativesInfographicES',
    'ECPreservativesInfographicNL',
    'ECFirstEndocrineCall2019',
    'ECMandateM3892006',
]
ESCAPES = str.maketrans({
    '\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
    '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}',
    '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
})
INLINE = re.compile(
    r'\[\[\d+\]\]\(BIBLIOGRAPHY\.md#ref-\d+\)'
    r'(?: \[\[\d+\]\]\(BIBLIOGRAPHY\.md#ref-\d+\))*'
    r'|\[([^\[\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|\*([^*]+)\*'
)

PREAMBLE = r'''
\documentclass[11pt,a4paper,oneside,openany]{book}
\usepackage{libertinus}
\usepackage[a4paper,inner=29mm,outer=29mm,top=25mm,bottom=24mm]{geometry}
\usepackage{microtype}
\usepackage{enumitem}
\usepackage{array}
\usepackage{longtable}
\usepackage{needspace}
\usepackage{etoolbox}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{zref-user,zref-abspage}
\usepackage{pdfpages}
\usepackage{fontspec}
\IfFontExistsTF{Arial Narrow}{\newfontfamily\annexfont{Arial Narrow}}{\newfontfamily\annexfont{Liberation Sans Narrow}}
\usepackage[pagebackref,hypertexnames=true]{hyperref}
\definecolor{ink}{HTML}{243041}
\definecolor{lawblue}{HTML}{214878}
\definecolor{rulegrey}{HTML}{C1C9D3}
\hypersetup{colorlinks,linkcolor=lawblue,citecolor=lawblue,urlcolor=lawblue,
  pdftitle={Smart Control of Cosmetics}}
\renewcommand{\thechapter}{\Roman{chapter}}
\renewcommand{\bibname}{Bibliography}
\titleformat{\chapter}[display]{\normalfont\color{ink}}%
  {\large\scshape\chaptertitlename\ \thechapter}{9pt}{\LARGE\bfseries\raggedright\hyphenpenalty=10000\relax}
\titlespacing*{\chapter}{0pt}{18pt}{24pt}
\renewcommand*{\backref}[1]{}
\renewcommand*{\backrefsep}{, }
\renewcommand*{\backreftwosep}{, }
\renewcommand*{\backreflastsep}{, }
\renewcommand*{\backrefalt}[4]{%
  \ifnum#1>0\relax\space\emph{Cited in pg.}\ #2.\fi}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt plus 1pt}
\setlength{\headheight}{15pt}
\setcounter{tocdepth}{0}
\makeatletter
\patchcmd{\l@chapter}{\setlength\@tempdima{1.5em}}{\setlength\@tempdima{3.7em}}{}%
  {\PackageError{SmartControlCosmetics}{Cannot set width of chapter numbers in the contents}{}}
\patchcmd{\l@chapter}{\vskip 1.0em \@plus\p@}{\vskip 0.38em \@plus\p@}{}%
  {\PackageError{SmartControlCosmetics}{Cannot set chapter spacing in the contents}{}}
\makeatother
\setlist{itemsep=3pt,topsep=4pt,leftmargin=*}
\setlength{\emergencystretch}{4em}
\fancypagestyle{running}{%
  \fancyhf{}
  \fancyhead[L]{\small\scshape Smart Control of Cosmetics}
  \fancyfoot[C]{\small\thepage}
  \renewcommand{\headrulewidth}{0.3pt}}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\small\thepage}
  \renewcommand{\headrulewidth}{0pt}}
\newcommand{\facsimilecredit}{}
\fancypagestyle{sourcefacsimile}{%
  \fancyhf{}
  \fancyfoot[L]{\small\facsimilecredit}
  \fancyfoot[R]{\small\thepage}
  \renewcommand{\headrulewidth}{0pt}}
\newenvironment{lawtext}{%
   \begin{list}{}{\setlength{\leftmargin}{13pt}\setlength{\rightmargin}{13pt}}
   \item\relax\color{lawblue}\itshape\small\raggedright
}{\end{list}}
\begin{document}
\color{ink}
\pagenumbering{roman}
\thispagestyle{empty}
\vspace*{47mm}
{\color{lawblue}\rule{\linewidth}{0.55pt}\par}
\vspace{9mm}
{\Huge\rmfamily Smart Control of Cosmetics\par}
\vspace{4mm}
{\Large\itshape The Product Information File\par}
\vspace{3mm}
{\large European Union, Spain, the Netherlands and the United Kingdom\par}
\vfill
{\small Regulation (EC) No 1223/2009 as amended by Regulation (EU) 2026/2655\par}
\vspace{1mm}
{\small Edition of 02.01.2027\par}
\clearpage
\tableofcontents
\clearpage
\pagenumbering{arabic}
\pagestyle{running}
'''


def citation_key(number):
    return CITATION_KEYS[int(number) - 1]


def inline(text, source):
    pieces = []
    position = 0
    for match in INLINE.finditer(text):
        pieces.append(text[position:match.start()].translate(ESCAPES))
        citations = CITE.findall(match[0])
        if citations:
            keys = ','.join(citation_key(number) for number in citations)
            pieces.append(r'\cite{' + keys + '}')
        elif match[1]:
            label, url = match[1], match[2]
            if url == 'CONTENTS.md':
                pieces.append(r'\hyperlink{book-contents}{' + label.translate(ESCAPES) + '}')
            elif url == COMMISSION_APPENDIX:
                pieces.append(r'\hyperref[book:commission-documents]{' + label.translate(ESCAPES) + '}')
            elif url in {
                'APPENDIX-PIF-MODEL.md': 'pif-model',
                'APPENDIX-MARKET-MATRIX.md': 'market-matrix',
                'APPENDIX-ANALYTICAL-ATLAS.md': 'analytical-atlas',
                'APPENDIX-CASE-DIGEST.md': 'case-digest',
                'APPENDIX-RECOVERED-SOURCES.md': 'recovered-sources',
                'APPENDIX-NAVIGATION-INDEX.md': 'navigation-index',
            }:
                target = {
                    'APPENDIX-PIF-MODEL.md': 'pif-model',
                    'APPENDIX-MARKET-MATRIX.md': 'market-matrix',
                    'APPENDIX-ANALYTICAL-ATLAS.md': 'analytical-atlas',
                    'APPENDIX-CASE-DIGEST.md': 'case-digest',
                    'APPENDIX-RECOVERED-SOURCES.md': 'recovered-sources',
                    'APPENDIX-NAVIGATION-INDEX.md': 'navigation-index',
                }[url]
                pieces.append(r'\hyperref[book:' + target + ']{' + label.translate(ESCAPES) + '}')
            elif chapter_link := re.fullmatch(r'CHAPTER-([IVXLCDM]+)\.md', url):
                pieces.append(r'\hyperref[book:chapter:' + chapter_link[1] + ']{' +
                              label.translate(ESCAPES) + '}')
            else:
                if not url.startswith(('https://', 'http://')):
                    url = PUBLIC_REPOSITORY + (source.parent / url).resolve().relative_to(ROOT).as_posix()
                pieces.append(r'\href{' + url.translate(ESCAPES) + '}{' + label.translate(ESCAPES) + '}')
        elif match[3]:
            pieces.append(r'\textbf{' + match[3].translate(ESCAPES) + '}')
        else:
            pieces.append(r'\emph{' + match[4].translate(ESCAPES) + '}')
        position = match.end()
    pieces.append(text[position:].translate(ESCAPES))
    return ''.join(pieces)


def manuscript_paths():
    links = re.findall(r'^\|[^|]*\|\s*\[[^\]]+\]\(([^/()]+\.md)\)', (BOOK / 'CONTENTS.md').read_text(), re.M)
    return [BOOK / name for name in links if name != BIBLIOGRAPHY.name]


def legal_block(block, source):
    chunks = []
    for line in block.splitlines():
        text = line.removeprefix('>').strip()
        if text.startswith(('**Article ', '**Recital (', '**Preamble to Annexes ')):
            chunks.append(r'\needspace{4\baselineskip}')
        elif re.match(r'\*\*(?:\d+\.|PART [AB]\b)', text):
            chunks.append(r'\needspace{3\baselineskip}')
        chunks.append(inline(text, source))
    return '\n'.join(chunks)


def chapter(source):
    text = source.read_text()
    chunks = []
    if source.name == 'APPENDIX-COMPACT-ANNEXES.md':
        chunks.append(r'\newgeometry{left=10mm,right=10mm,top=12mm,bottom=12mm}')
    for block in re.split(r'\n\n+', text.strip()):
        if block.startswith('# '):
            title = block[2:]
            numbered = re.fullmatch(r'Chapter ([IVXLCDM]+)\. (.+)', title)
            if numbered:
                chunks.append(r'\chapter{' + named_title(numbered[2], source) +
                              r'}\label{book:chapter:' + numbered[1] + '}')
            else:
                title = named_title(title, source)
                label = {
                    'INTRODUCTION.md': r'\label{book:introduction}\zlabel{book:introduction-physical}',
                    COMMISSION_APPENDIX: r'\label{book:commission-documents}',
                    'APPENDIX-PIF-MODEL.md': r'\label{book:pif-model}',
                    'APPENDIX-MARKET-MATRIX.md': r'\label{book:market-matrix}',
                    'APPENDIX-ANALYTICAL-ATLAS.md': r'\label{book:analytical-atlas}',
                    'APPENDIX-CASE-DIGEST.md': r'\label{book:case-digest}',
                    'APPENDIX-RECOVERED-SOURCES.md': r'\label{book:recovered-sources}',
                    'APPENDIX-NAVIGATION-INDEX.md': r'\label{book:navigation-index}',
                    'APPENDIX-COMPACT-ANNEXES.md': r'\label{book:compact-annexes}',
                }[source.name]
                chunks.append(r'\chapter*{' + title + '}' + label +
                              r'\addcontentsline{toc}{chapter}{' + title + '}')
        elif source.name == COMMISSION_APPENDIX and (facsimile := FACSIMILE.fullmatch(block)):
            caption, file = facsimile.groups()
            document = (BOOK / file).resolve()
            if not document.is_relative_to(ROOT / 'laws') or not document.is_file():
                raise ValueError(f'Invalid appendix facsimile: {file}')
            chunks.append(r'\begingroup\renewcommand{\facsimilecredit}{' + caption.translate(ESCAPES) + '}'
                          r'\includepdf[pages=-,scale=0.89,pagecommand={\thispagestyle{sourcefacsimile}}]{'
                          + file.translate(ESCAPES) + r'}\endgroup')
        elif block.startswith(('## ', '### ')):
            marker, title = block.split(' ', 1)
            numbered = (re.fullmatch(r'[IVXLCDM]+\.\d+\. (.+)', title)
                        if source.name.startswith('CHAPTER-') else None)
            level = 'section' if len(marker) == 2 else 'subsection'
            star = '' if numbered else '*'
            if level == 'section':
                reserve = (10 if source.name == 'APPENDIX-RECOVERED-SOURCES.md'
                           else 8 if title.startswith('Annex ') else 5)
                chunks.append(rf'\needspace{{{reserve}\baselineskip}}')
            title = named_title(numbered[1] if numbered else title, source)
            chunks.append('\\' + level + star + '{' + title + '}')
        elif block.startswith('>'):
            chunks.append(r'\begin{lawtext}' + '\n' + legal_block(block, source) + '\n' + r'\end{lawtext}')
        elif block.startswith('|'):
            chunks.append(markdown_table(block, source))
        elif re.match(r'^(?:\d+\. |[-*] )', block):
            env = 'enumerate' if block[0].isdigit() else 'itemize'
            items = re.split(r'(?:^|\n)(?:\d+\. |[-*] )', block)[1:]
            chunks.append('\\begin{' + env + '}\n' + '\n'.join(
                r'\item ' + inline(item, source) for item in items) + '\n\\end{' + env + '}')
        else:
            chunks.append(inline(block, source))
    if source.name == 'APPENDIX-COMPACT-ANNEXES.md':
        chunks.append(r'\input{ANNEXES-II-X-compact.tex}')
    return '\n\n'.join(chunks)


def named_title(text, source):
    return inline(text.replace(' · ', ' — '), source)


def markdown_table(block, source):
    rows = [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in block.splitlines()]
    if len(rows) < 3 or not all(re.fullmatch(r':?-{3,}:?', cell) for cell in rows[1]):
        raise ValueError(f'Unsupported Markdown table in {source.name}')
    columns = len(rows[0])
    if columns not in (2, 3, 4, 5) or any(len(row) != columns for row in rows):
        raise ValueError(f'Invalid Markdown table width in {source.name}')
    proportions = {2: (.24, .69), 3: (.19, .29, .45),
                   4: (.17, .23, .24, .29),
                   5: (.15, .17, .19, .20, .22)}[columns]
    if source.name == 'APPENDIX-CASE-DIGEST.md' and columns == 3:
        proportions = (.26, .31, .36)
    elif source.name == 'APPENDIX-RECOVERED-SOURCES.md' and columns == 3:
        proportions = (.26, .29, .38)
    proportions = {
        'Point': (.07, .47, .39),
        'Derogation request under Article 15(6)': (.36, .13, .19, .25),
        'Provision of Regulation (EC) No 1223/2009': (.24, .39, .14, .16),
        'Article 19(1), first subparagraph': (.30, .16, .47),
        'Source of the classified substance': (.27, .33, .33),
    }.get(rows[0][0], proportions)
    spec = '@{}' + ''.join(
        rf'>{{\raggedright\arraybackslash}}p{{{width:.2f}\linewidth}}'
        for width in proportions) + '@{}'
    def row(cells, heading=False):
        rendered = [inline(cell, source) for cell in cells]
        if heading:
            rendered = [r'\textbf{' + cell + '}' for cell in rendered]
        return ' & '.join(rendered) + r' \\ \hline'
    return ('\n'.join([r'\begingroup\small\setlength{\tabcolsep}{3pt}',
                       r'\begin{longtable}{' + spec + '}',
                       r'\hline', row(rows[0], True), r'\endfirsthead',
                       r'\hline', row(rows[0], True), r'\endhead'] +
                      [row(cells) for cells in rows[2:]] +
                      [r'\end{longtable}', r'\endgroup']))


def entries():
    return REFERENCE.findall(PAGE_SUFFIX.sub('', BIBLIOGRAPHY.read_text()))


def build_tex(paths, references):
    written = '\n\n'.join(chapter(path) for path in paths)
    definition = '\n\n'.join(
        r'\bibitem{' + citation_key(number) + '} ' + inline(item, BIBLIOGRAPHY)
        for number, item in references
    )
    configured = PREAMBLE.replace(r'\tableofcontents', r'\hypertarget{book-contents}{}\tableofcontents')
    appendix = (r'\clearpage\phantomsection\addcontentsline{toc}{chapter}{Bibliography}'
                + '\n' + r'\begingroup\interlinepenalty=10000')
    return configured.strip() + '\n\n' + written + '\n\n' + appendix + '\n' + (
        rf'\begin{{thebibliography}}{{{len(references)}}}' + '\n' + r'\small\setlength{\itemsep}{4pt plus 1pt}' + '\n' + definition + '\n\n' +
        r'\end{thebibliography}' + '\n' + r'\endgroup' + '\n' + r'\end{document}' + '\n'
    )


def refresh_bibliography(references, backlinks, prefix_pages):
    current = PAGE_SUFFIX.sub('', BIBLIOGRAPHY.read_text())
    link = '../' + PDF.relative_to(ROOT).as_posix()
    for number, item in references:
        pages = sorted(backlinks[citation_key(number)])
        if not pages:
            raise ValueError(f'Reference {number} has no cited page')
        locations = ', '.join(f'[{page}]({link}#page={prefix_pages + page})' for page in pages)
        current = current.replace(item, f'{item} *Cited in pg.* {locations}.', 1)
    BIBLIOGRAPHY.write_text(current)


def main():
    subprocess.run(['python3', str(BOOK / 'generate_compact_annexes.py')], check=True)
    paths = manuscript_paths()
    references = entries()
    citation_order = list(dict.fromkeys(n for path in paths for n in CITE.findall(path.read_text())))
    if citation_order != [n for n, _ in references] or len(references) != len(CITATION_KEYS):
        raise ValueError('The bibliography must list all citations in first-use order')
    TEX.write_text(build_tex(paths, references))
    with TemporaryDirectory(prefix='smart-control-book-') as temporary:
        build = Path(temporary)
        command = ['latexmk', '-xelatex', '-interaction=nonstopmode', '-halt-on-error',
                   f'-outdir={build}', str(TEX)]
        run = subprocess.run(command, cwd=BOOK, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if run.returncode:
            raise RuntimeError(run.stdout[-7000:])
        brf = (build / TEX.with_suffix('.brf').name).read_text()
        backlinks = defaultdict(set)
        for keys, page in re.findall(r'\\backcite\s*\{([^}]+)\}\{\{(\d+)\}', brf):
            for key in keys.split(','):
                backlinks[key].add(int(page))
        labels = (build / TEX.with_suffix('.aux').name).read_text()
        intro = re.search(r'\\newlabel\{book:introduction\}\{\{[^}]*\}\{(\d+)\}', labels)
        if intro is None:
            raise ValueError('Introduction page label missing from LaTeX output')
        intro_page = int(intro[1])
        if intro_page != 1:
            raise ValueError('Book numbering must start on the Introduction')
        physical = re.search(r'\\zref@newlabel\{book:introduction-physical\}\{.*?\\abspage\{(\d+)\}', labels)
        if physical is None:
            raise ValueError('Introduction physical page missing from LaTeX output')
        PDF.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(build / PDF.name, PDF)
        shutil.copyfile(TEX, TEX.with_suffix('.txt'))
        refresh_bibliography(references, backlinks, prefix_pages=int(physical[1]) - intro_page)
        print(f'Built {PDF.name} with cited-page links for {len(references)} references')


if __name__ == '__main__':
    main()
