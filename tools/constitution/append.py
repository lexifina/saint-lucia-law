"""Recreate what was added to this repo for the constitution's own parts and named instruments.

    python -X utf8 tools/constitution/append.py SRC_DIR

1. British Nationality Act 1948 (named by sections 99 and 104): runs tools/constitution/ukleg.py (stdlib) on the
   legislation.gov.uk enacted XML into foreign/united-kingdom/1948-british-nationality-act/.
2. The Saint Lucia Constitution Order 1978 (S.I. 1978/1901), the Order that made the Constitution: downloads the
   legislation.gov.uk scan into SRC_DIR, OCRs pages 3 and 96-99 (tools/constitution/ocrpdf.py; needs pypdfium2 and
   Tesseract with the eng language data), then tools/constitution/order1978.py writes
   constitution/constitution-order-1978/ (preamble, sections 1-3, signature, Schedule 2 paragraphs 1-12,
   footnotes), applying the proof-reading corrections in tools/constitution/order1978-fixes.json.
Commits are made by hand (see the commit messages for identity, dates and trailers).
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / 'tools' / 'constitution'
PDF = 'https://www.legislation.gov.uk/uksi/1978/1901/pdfs/uksi_19781901_en.pdf'


def run(*a):
    subprocess.run([sys.executable, '-X', 'utf8', *map(str, a)], cwd=ROOT, check=True)


def main():
    src = Path(sys.argv[1]).resolve()
    src.mkdir(parents=True, exist_ok=True)
    run(T / 'ukleg.py', '--src', src, '--uri', 'ukpga/Geo6/11-12/56',
        '--dir', 'foreign/united-kingdom/1948-british-nationality-act', '--slug', 'saint-lucia',
        '--named', 'Constitution of Saint Lucia, sections 99 and 104', '--in-force', '1949-01-01',
        '--basis', 'section 34(2): "This Act shall come into force on the first day of January, nineteen hundred '
                   'and forty-nine"')
    pdf = src / 'uksi_19781901_en.pdf'
    if not pdf.exists():
        req = urllib.request.Request(PDF, headers={'User-Agent': 'Mozilla/5.0'})
        pdf.write_bytes(urllib.request.urlopen(req, timeout=300).read())
    for p in (3, 96, 97, 98, 99):
        run(T / 'ocrpdf.py', pdf, src / 'o', '--pages', str(p))
    run(T / 'order1978.py', src / 'o', ROOT / 'constitution' / 'constitution-order-1978', T / 'order1978-fixes.json')


if __name__ == '__main__':
    main()
