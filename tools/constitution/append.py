"""Recreate what was added to this repo for the constitution's own parts and named instruments.

    python -X utf8 tools/constitution/append.py SRC_DIR

1. British Nationality Act 1948 (named by sections 99 and 104): runs tools/constitution/ukleg.py (stdlib) on the
   legislation.gov.uk enacted XML into foreign/united-kingdom/1948-british-nationality-act/.
2. The Saint Lucia Constitution Order 1978 (S.I. 1978/1901), the Order that made the Constitution: downloads the
   legislation.gov.uk scan into SRC_DIR, OCRs pages 3 and 96-99 (tools/constitution/ocrpdf.py; needs pypdfium2 and
   Tesseract with the eng language data), then tools/constitution/order1978.py writes
   constitution/constitution-order-1978/ (preamble, sections 1-3, signature, Schedule 2 paragraphs 1-12,
   footnotes), applying the proof-reading corrections in tools/constitution/order1978-fixes.json.
3. Schedule 1 to that Order, the Constitution of Saint Lucia as made (in force 22 February 1979): OCRs pages 4-95 of
   the same scan at 288 dpi with word boxes (ocrpdf.py --tsv --psm 4), then tools/constitution/schedule1978.py
   writes constitution/constitution-order-1978/schedule-1/ (preamble, sections 1-124, Schedules 1-3), applying the
   corrections read on the scan in tools/constitution/schedule1978-fixes.txt.
4. foreign/united-kingdom/1889-interpretation-act/: the Interpretation Act 1889 (52 & 53 Vict. c. 63) as enacted, named
   in s. 124(12) and (14). legislation.gov.uk publishes it only as a page scan; the text was transcribed from that scan
   and proof-read, so it is not regenerated here: tools/constitution/ukscan.py checks it word by word against a fresh OCR.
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
    run(T / 'ocrpdf.py', pdf, src / 's1', '--pages', '4-95', '--dpi', '288', '--psm', '4', '--tsv')
    run(T / 'schedule1978.py', src / 's1', T / 'schedule1978-fixes.txt',
        ROOT / 'constitution' / 'constitution-order-1978' / 'schedule-1')


if __name__ == '__main__':
    main()
