#!/usr/bin/env python3
"""Retrieve the reference PDFs from the publishers listed in the casebook."""
import csv
from hashlib import sha256
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


def main():
    root = Path(__file__).resolve().parent
    with (root / "document-register.tsv").open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream, delimiter="\t"))
    (root / "supplier-documents").mkdir(exist_ok=True)
    incomplete = False
    for record in records:
        target = root / record["local_pdf"]
        expected = record["sha256"]
        if target.is_file() and sha256(target.read_bytes()).hexdigest() == expected:
            print(f"{record['document_id']}: verified")
            continue
        try:
            with urlopen(record["public_source_url"], timeout=25) as response:
                data = response.read()
        except (URLError, OSError) as exc:
            print(f"{record['document_id']}: {exc}")
            incomplete = True
            continue
        if not data.startswith(b"%PDF-"):
            print(f"{record['document_id']}: the publisher did not return a PDF")
            incomplete = True
            continue
        if sha256(data).hexdigest() != expected:
            updated = target.with_name(f"{target.stem}-current.pdf")
            updated.write_bytes(data)
            print(f"{record['document_id']}: publisher copy differs from the cited snapshot. Saved as {updated.name}")
            incomplete = True
            continue
        target.write_bytes(data)
        print(f"{record['document_id']}: downloaded and verified")
    return int(incomplete)


if __name__ == "__main__":
    raise SystemExit(main())
