# Smart Control of Cosmetics

An English-language book on the Product Information File (PIF) for cosmetic products in the European Union, with detailed treatment of Spain, the Netherlands and the United Kingdom.

[Smart Control of Cosmetics · PDF](output/pdf/Smart-Control-of-Cosmetics.pdf) · [The Cosmetic Product Information File · PDF](pif-casebook/PIF_Casebook_F01_P01.pdf) · [Casebook and supplier documents · ZIP](pif-casebook/PIF_Casebook_F01_P01.zip)

Both books apply [Regulation (EU) 2026/2655](https://eur-lex.europa.eu/eli/reg/2026/2655/oj/eng). [Section IV.7](book/CHAPTER-IV.md#iv7-regulation-eu-20262655--provisions-and-dates-of-application) gives the dates. The [market matrix](book/APPENDIX-MARKET-MATRIX.md) follows the F-01 cream and P-01 perfume through release, distribution and distance sales. Article 19(7) applies from 19 January 2028.

## Source collection

| Collection | Contents |
| --- | --- |
| [European Union · English](laws/eu/en/) | EU-wide legislation and supporting publications |
| [España · español](laws/es/es/) | Spanish national texts and official Spanish versions of EU texts |
| [Nederland · Nederlands](laws/nl/nl/) | Dutch national texts and official Dutch versions of EU texts |
| [France · français](laws/fr/fr/cosmetics/decisions/) | French decisions cited in the cosmetics-company case register |
| [United Kingdom · UK English](laws/uk/en-GB/) | [Great Britain](laws/uk/en-GB/great-britain/), [Northern Ireland](laws/uk/en-GB/northern-ireland/) and [UK instruments and references shared by both](laws/uk/en-GB/shared/) |

Start with the [archived-text index](laws/INDEX.tsv), the [regulator and standards references](laws/REFERENCES.md) and the [coverage record](laws/COVERAGE.md). The [Commission source register](laws/COMMISSION-COSMETICS-SOURCES.md) identifies the sources used in the topic chapters and their archive status. The index records the publisher, official publication link, download link, language, version, file size and SHA-256. EU instruments collected for Northern Ireland are present as physical copies in both collections.

## Book

Read the [Introduction](book/INTRODUCTION.md) for the purpose of the PIF, the markets covered and an example of how a formulation change can affect the file.

The [table of contents](book/CONTENTS.md) follows Chapters I–X of Regulation (EC) No 1223/2009 after the Introduction. Chapter III contains the detailed treatment of the five components of the PIF under Article 11(2). Annex I supplies the structure for the cosmetic product safety report within that chapter.

The complete manuscript contains the Introduction, [Chapters I–X](book/CONTENTS.md), eleven [European Commission topic chapters](book/CONTENTS.md#european-commission-topics), a dedicated [chapter on analytical methods](book/CHAPTER-XXII.md), a [register of cosmetics and fragrance decisions](book/CHAPTER-XXIII.md), including a [survey of national judgments in 22 jurisdictions](book/CHAPTER-XXIII.md#xxiii11-national-court-decisions-on-cosmetics), a detailed [IFRA and fragrance-allergen comparison](book/CHAPTER-XXIV.md), and the final [Bibliography](book/BIBLIOGRAPHY.md). The practical appendices contain a [worked PIF for a fictional face cream and perfume](book/APPENDIX-PIF-MODEL.md), a [market and date matrix](book/APPENDIX-MARKET-MATRIX.md), an [analytical method atlas](book/APPENDIX-ANALYTICAL-ATLAS.md), [national decision cards](book/APPENDIX-CASE-DIGEST.md) and a [navigation index](book/APPENDIX-NAVIGATION-INDEX.md). The [recovered-source appendix](book/APPENDIX-RECOVERED-SOURCES.md) lists the recovered Commission documents that support work under the Regulation. It gives Articles 1–40, with Article 14a, and Annex I of Regulation (EC) No 1223/2009 as amended by [Regulation (EU) 2026/2655](laws/eu/en/cosmetics/amendments/32026R2655.txt) and applicable from 18.01.2027. The complete legal annexes are in the archived publisher editions. The [paginated PDF](output/pdf/Smart-Control-of-Cosmetics.pdf) presents the legal text in blue italics and links each bibliography entry back to the pages that cite it. The [Commission-document appendix](book/APPENDIX-COMMISSION-DOCUMENTS.md) reproduces three Commission documents to read with the Regulation. The [LaTeX source](book/Smart-Control-of-Cosmetics.tex) uses the original facsimile files in the repository to reproduce the documentary appendix. [Annexes II–X](book/APPENDIX-COMPACT-ANNEXES.md) appear after the chapters; Annex I appears in Chapter III.

## Rebuild and reproduce

The build requires Python 3, XeLaTeX, `latexmk`, the LaTeX packages declared in the TeX source, and Arial Narrow or Liberation Sans Narrow available to XeLaTeX. The document uses the Libertinus LaTeX package. The repository includes the generated annex TeX, the source text used to regenerate it, and the Commission facsimiles referenced by the book. Keep the `book/` and `laws/` directory layout so the relative paths resolve.

To regenerate the LaTeX source, its TXT copy, the PDF and bibliography page links after a manuscript edit, run the following from the repository root.

```sh
python3 book/build_book.py
```

To compile the supplied TeX directly from the repository root, run the following.

```sh
cd book
latexmk -xelatex -interaction=nonstopmode -halt-on-error Smart-Control-of-Cosmetics.tex
```

The three calculation scripts reproduce the F-01 and P-01 examples and their analytical reports. Keep them together in `book/` and run the following from the repository root.

```sh
python3 book/pif-f01-calculations.py
python3 book/pif-p01-calculations.py
python3 book/analytical-atlas-calculations.py
```
