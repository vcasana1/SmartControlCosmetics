# Publisher formats and outstanding editions

The [index](INDEX.tsv) records successful full-text downloads. Older originals in English were also retrieved from the UK National Archives' EU law collection when appropriate. Applicable consolidated texts are listed separately where they were available.

| Instrument | Editions still pending in the archive | Official access |
| --- | --- | --- |
| Council Directive 75/324/EEC on aerosol dispensers | Original in Spanish and Dutch. The consolidated versions and the English original are archived. | [Original edition](https://eur-lex.europa.eu/eli/dir/1975/324/oj) |
| Council Directive 76/211/EEC on certain prepackaged products | Original in Spanish and Dutch. The consolidated versions and the English original are archived. | [Original edition](https://eur-lex.europa.eu/eli/dir/1976/211/oj) |
| Council Directive 85/374/EEC on liability for defective products | Original in Spanish and Dutch. The English original and the successor Directive (EU) 2024/2853 are archived. | [Original edition](https://eur-lex.europa.eu/eli/dir/1985/374/oj) |
| Directive 94/62/EC on packaging and packaging waste | Original in Spanish and Dutch. The consolidated versions and the English original are archived. | [Original edition](https://eur-lex.europa.eu/eli/dir/1994/62/oj) |
| Directive 98/6/EC on consumer price indications | Original in Spanish and Dutch. The consolidated versions are archived. | [Original edition](https://eur-lex.europa.eu/eli/dir/1998/6/oj) |
| EU–UK Withdrawal Agreement | Spanish and Dutch editions. The English adopted text is archived in the EU and UK collections. | [Official edition](https://eur-lex.europa.eu/eli/treaty/withd_2020/sign) |

The REACH collection includes the full Official Journal republication correcting the original and a consolidated text. The [IFRA record](eu/en/industry-guidance/IFRA.md) lists direct publisher files and verified checksums. The accompanying local source archive includes the publisher files in the corresponding EU, Spain and UK directories under `laws/`. The [ECHA references](REFERENCES.md#european-union) link to the agency's live guidance and registers.

The [Commission cosmetovigilance collection](https://single-market-economy.ec.europa.eu/sectors/cosmetics/market-surveillance_en) is archived, together with the Commission reporting guidelines, Forms A and C, and the instructions for Forms A and C from official national authorities. The downloadable national SUE contact list, Form B and the Form B instructions remained unavailable on 29.11.2026. The collection links to those documents.

GitHub's secret scanner rejected two UK legislative XML files containing publisher-generated reference identifiers. The archive contains the official printer PDFs for S.I. 2019/758 and S.I. 2009/2824, with the revised text available from the publisher links in the index. Other affected UK XML snapshots have repository-local technical identifiers. The legislative and editorial text nodes were checked against the original XML and are unchanged. The index retains the original download link and checksum for each adapted file.

### Article 34 directory of competent authorities and poison centres

On **29.11.2026** the [Commission cosmetics page](https://single-market-economy.ec.europa.eu/sectors/cosmetics_en#contacts) loaded and still linked to [DocsRoom record 64695](https://ec.europa.eu/docsroom/documents/64695). That address issued an HTTP 301 redirect to CIRCABC, which redirected the request with HTTP 307 to a temporary unavailability page. The final HTTP 200 response contained that error page. The native and PDF attachment links both pointed to the same [CIRCABC download endpoint](https://webgate.ec.europa.eu/circabc-ewpp/rest/download/b40bdbf7-e401-4f58-8cd5-12908b01f997). A separate direct request to that endpoint also returned HTML.

The [archived Commission metadata](eu/en/cosmetics/administration/EC-Article34-DocsRoom-64695-metadata.json) identify the English workbook `2025-02-04 List of competent authorities and poison centres.xlsx` and record public release on **11.02.2025**. The Excel and PDF files could not be retrieved. The metadata are also available in the [archived DocsRoom response](https://web.archive.org/web/20251228104820id_/https://ec.europa.eu/docsroom/documents/64695).

Use the [AEMPS cosmetics market contacts](https://www.aemps.gob.es/cosmeticos/control-del-mercado/puntos-de-contacto/) and the [INTCF toxicology directory](https://www.mjusticia.gob.es/BUSCADIR/ServletControlador?apartado=buscadorToxicologicos&lang=es_es) for Spain, and the [NVWA cosmetics page](https://www.nvwa.nl/onderwerpen/productveiligheid/cosmetica) and the [NVIC contact page](https://www.nvic.umcutrecht.nl/nvic/nl/contact) for the Netherlands.
