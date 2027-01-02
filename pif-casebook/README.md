# The Cosmetic Product Information File

Libro independiente con los expedientes de la crema facial F-01 y el perfume hidroalcohólico P-01. El texto sigue en inglés y conserva las maquetas de etiqueta en español. Ambos expedientes son ejemplos didácticos. Los documentos comerciales se identifican por emisor, producto y versión.

El [Reglamento (UE) 2026/2655](https://eur-lex.europa.eu/eli/reg/2026/2655/oj/spa) modifica el Reglamento (CE) 1223/2009. Los apartados B.7 a B.9 distinguen la introducción en el mercado, la duración mínima de los lotes y las obligaciones de venta a distancia del artículo 19.7, aplicables desde el 19 de enero de 2028.

## Archivos

- [PIF_Casebook_F01_P01.pdf](PIF_Casebook_F01_P01.pdf) contiene el libro.
- `PIF_Casebook_F01_P01.tex` es el fuente TeX autónomo.
- `PIF_Casebook_F01_P01.txt` contiene el mismo código que el archivo TeX.
- [ZIP completo](PIF_Casebook_F01_P01.zip) incluye los 26 PDF originales en `supplier-documents/`, con los nombres del registro.
- `download-supplier-documents.py` descarga las fichas, declaraciones y certificados directamente de sus fuentes públicas. Usa los códigos que aparecen en el libro y comprueba los SHA-256 del registro.
- `document-register.tsv` relaciona cada código con su PDF, número de páginas, SHA-256 y enlace público.
- `book/` contiene los cuatro scripts de cálculo y los textos de los dos capítulos de documentación comercial. Los casos se compilan directamente desde el TeX.

## Compilación y cálculos

Desde la carpeta del libro, con XeLaTeX y latexmk en una distribución TeX Live o MacTeX. El fuente usa los paquetes libertinus, geometry, microtype, enumitem, array, longtable, needspace, fancyhdr, titlesec, xcolor, hyperref y bookmark. La compilación es local y no necesita descargar de nuevo las fichas.

```sh
latexmk -xelatex -interaction=nonstopmode -halt-on-error PIF_Casebook_F01_P01.tex
```

Los scripts funcionan con la biblioteca estándar de Python 3.

```sh
python3 book/pif-f01-calculations.py
python3 book/pif-p01-calculations.py
python3 book/analytical-atlas-calculations.py
python3 book/supplier-allergen-calculations.py
```

## Volver a descargar los documentos de proveedores

```sh
python3 download-supplier-documents.py
```

El script guarda las copias en `supplier-documents/`. Si el emisor devuelve un PDF distinto del que se estudia en el libro, el archivo se guarda con el sufijo `-current.pdf`. Los documentos también se pueden abrir con los enlaces del libro o del registro.
