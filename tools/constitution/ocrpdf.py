"""OCR a scanned PDF page by page with Tesseract, without PIL.

    python ocrpdf.py <pdf> <outprefix> [--pages 1-12] [--dpi 300] [--lang eng] [--psm N] [--tsv]

Renders each page in grayscale with pypdfium2, writes <outprefix>-pNNN.pgm, runs Tesseract (no console window;
language data from TESSDATA_PREFIX or the default) and leaves <outprefix>-pNNN.txt.
Pages whose .txt already exists are skipped, so a stopped run can be resumed.
--tsv also leaves <outprefix>-pNNN.tsv (word boxes), used by schedule1978.py.
"""
import argparse
import os
import subprocess
import pypdfium2 as pdfium

TESS = os.environ.get('TESSERACT', 'tesseract')
TD = os.environ.get('TESSDATA_PREFIX', '')

ap = argparse.ArgumentParser()
ap.add_argument('pdf'); ap.add_argument('out')
ap.add_argument('--pages', default=''); ap.add_argument('--dpi', type=int, default=300)
ap.add_argument('--lang', default='eng'); ap.add_argument('--psm', default='')
ap.add_argument('--tsv', action='store_true')
a = ap.parse_args()
doc = pdfium.PdfDocument(a.pdf)
lo, hi = (1, len(doc))
if a.pages:
    x, _, y = a.pages.partition('-'); lo, hi = int(x), int(y or x)
for i in range(lo - 1, min(hi, len(doc))):
    base = f'{a.out}-p{i+1:03d}'
    if os.path.exists(base + '.txt') and os.path.getsize(base + '.txt') > 0:
        continue
    bm = doc[i].render(scale=a.dpi / 72, grayscale=True)
    w, h, s = bm.width, bm.height, bm.stride
    buf = bytes(bm.buffer)
    with open(base + '.pgm', 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (w, h)); f.write(b''.join(buf[r * s:r * s + w] for r in range(h)))
    cmd = [TESS, base + '.pgm', base, '-l', a.lang] + (['--tessdata-dir', TD] if TD else []) + (['--psm', a.psm] if a.psm else []) + (['-c', 'tessedit_create_tsv=1', '-c', 'tessedit_create_txt=1'] if a.tsv else [])
    subprocess.run(cmd, capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT='1'), creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    os.remove(base + '.pgm')
    print(i + 1, flush=True)
