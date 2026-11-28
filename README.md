# Smart Control of Cosmetics

An English-language book on the Product Information File (PIF) for cosmetic products in the European Union, with detailed treatment of Spain, the Netherlands and the United Kingdom.

## Source collection

| Collection | Contents |
| --- | --- |
| [European Union · English](laws/eu/en/) | EU-wide legislation and supporting publications |
| [España · español](laws/es/es/) | Spanish national texts and official Spanish versions of EU texts |
| [Nederland · Nederlands](laws/nl/nl/) | Dutch national texts and official Dutch versions of EU texts |
| [United Kingdom · UK English](laws/uk/en-GB/) | [Great Britain](laws/uk/en-GB/great-britain/), [Northern Ireland](laws/uk/en-GB/northern-ireland/) and [UK instruments and references shared by both](laws/uk/en-GB/shared/) |

Start with the [archived-text index](laws/INDEX.tsv), the [regulator and standards references](laws/REFERENCES.md) and the [coverage record](laws/COVERAGE.md). The index records the publisher, official publication link, download link, language, version, file size and SHA-256. EU instruments collected for Northern Ireland are present as physical copies in both collections.

## Book

Read the [Introduction](book/INTRODUCTION.md) for the purpose of the PIF, the markets covered and an example of how a formulation change can affect the file.

The [table of contents](book/CONTENTS.md) follows Chapters I–X of Regulation (EC) No 1223/2009 after the Introduction. Chapter III contains the detailed treatment of the five components of the PIF under Article 11(2). Annex I supplies the structure for the cosmetic product safety report within that chapter.

The current manuscript contains the Introduction, [Chapter I](book/CHAPTER-I.md), [Chapter II](book/CHAPTER-II.md), [Chapter III](book/CHAPTER-III.md), [Chapter IV](book/CHAPTER-IV.md), [Chapter V](book/CHAPTER-V.md), [Chapter VI](book/CHAPTER-VI.md), [Chapter VII](book/CHAPTER-VII.md), [Chapter VIII](book/CHAPTER-VIII.md) and the final [Bibliography](book/BIBLIOGRAPHY.md). The [paginated PDF](output/pdf/Smart-Control-of-Cosmetics.pdf) presents the legal text in blue italics and links each bibliography entry back to the pages that cite it. The [LaTeX source](book/Smart-Control-of-Cosmetics.tex) is a complete document.

To regenerate the LaTeX source, PDF and cited-page links after a manuscript edit, run `python3 book/build_book.py` with XeLaTeX and `latexmk` installed.
