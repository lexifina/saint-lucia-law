"""usage: schedule1978.py <ocr prefix> <fixes.txt> <out dir>
Build constitution/constitution-order-1978/schedule-1/ (the Constitution of Saint Lucia as made, Schedule 1 to
S.I. 1978/1901) from the OCR of the legislation.gov.uk scan, pages 4-95 (Tesseract TSV and text per page, made by
ocrpdf.py --tsv at 288 dpi, psm 4: <prefix>-pNNN.tsv/.txt).

Body text: the words of each scan line inside the justified text column (its right edge is the commonest line end
on the page); marginal notes and page numbers are cut off. Marginal notes are taken instead from the Arrangement of
Sections (pages 4-8) and written as the line before each section's text, as in the Order's other parts. Centred
lines (chapter, part and italic headings) go before the next section. Every proof-reading correction, read on the
scan, is in the fixes file: `@page:top|old|new` replaces text in one OCR line, `@page:top|DEL|text` drops an OCR
line holding only marginal debris. Quotation marks printed as paired commas are normalised to “ ”.
Standard library only.
"""
import csv, re, sys, json, os, collections
P, FJ, OUT = sys.argv[1:4]


def quotes(t):
    """HMSO prints double quotes as two raised commas; OCR splits them into mixed clusters. Normalise clusters of 2+."""
    t = re.sub(r'(?<![\w])[“‘"\'`]{2,}(?=\w)', '“', t)
    t = re.sub(r'(?<=[\w.,;)])[”’"\'?]{2,}(?![\w])', lambda m: '”' + ('?' if m.group(0).endswith('?') and m.group(0).count('?') > 1 else ''), t)
    return t


def body_lines(P):
    """Body lines [page, indent, top, text] of pages 4-95, margin notes and page numbers cut off."""
    out = []
    for n in range(4, 96):
        rows = [r for r in csv.DictReader(open(f'{P}-p{n:03d}.tsv', encoding='utf-8'), delimiter='\t', quoting=3)
                if r['level'] == '5' and r['text'].strip()]
        pw = next(int(r['width']) for r in csv.DictReader(open(f'{P}-p{n:03d}.tsv', encoding='utf-8'), delimiter='\t', quoting=3) if r['level'] == '1')
        k = pw / 2380; WIDTH = 1250 * k
        H = max(int(r['top']) + int(r['height']) for r in rows)
        lines = collections.OrderedDict()
        for r in rows: lines.setdefault((r['block_num'], r['par_num'], r['line_num']), []).append(r)
        rc = collections.Counter()
        for ws in lines.values():
            rc[int(max(int(w['left']) + int(w['width']) for w in ws) // (6 * k))] += 1
        sm = {k: rc[k - 1] + rc[k] + rc[k + 1] for k in list(rc)}
        br = (max(sm, key=sm.get) * 6 + 3) * k
        bl = br - 1246 * k
        side = []
        page = []
        for ws in lines.values():
            body = [w for w in ws if int(w['left']) + int(w['width']) > bl - 3 * k and int(w['left']) < br - 2 * k]
            side += [w['text'] for w in ws if w not in body]
            if not body: continue
            t = ' '.join(w['text'] for w in body)
            top = int(body[0]['top'])
            page.append([n, round((int(body[0]['left']) - bl) / k), top, t])
        # drop the page number (digits only, low on the page) and the running 'Section 3' tag
        page = [l for l in page if not (l[3].strip().isdigit() and l[2] > 0.85 * H) and l[3].strip() != 'Section 3']
        out += page
    return out


# arrangement of sections (pages 4-8): side notes
arr = {}
txt = '\n'.join(open(f'{P}-p{n:03d}.txt', encoding='utf-8').read() for n in range(4, 9))
cur = None
for l in txt.split('\n'):
    l = l.strip()
    m = re.match(r'^(\d{1,3})[.,] (.+)$', l)
    if m and (cur is None or int(m.group(1)) == cur + 1):
        cur = int(m.group(1)); arr[cur] = m.group(2)
    elif cur and l and not arr[cur].endswith('.') and not l.isupper() and not l.startswith('Section'):
        arr[cur] = arr[cur][:-1] + l if arr[cur].endswith('-') and l[:1].islower() else arr[cur] + ' ' + l
MARK = re.compile(r'^(\(\w{1,5}\)|\d{1,3}\.|Provided|PART\b|CHAPTER\b|SCHEDULE\b)')
FX = {}
for l in open(FJ, encoding='utf-8').read().splitlines():
    if not l.strip(): continue
    k, a, b = l.split('|', 2); FX.setdefault(k, []).append((a, b))
used = set(); lines = []
for l in body_lines(P):
    if l[0] < 9: continue
    k = f'@{l[0]}:{l[2]}'
    dele = False
    for a, b in FX.get(k, []):
        if a == 'DEL':
            if l[3] != b: continue
            dele = True
        else:
            if a not in l[3] and len(FX[k]) > 0 and any(x == 'DEL' for x, _ in FX[k]): continue
            assert l[3].count(a) == 1, (k, a, l[3]); l[3] = l[3].replace(a, b)
        used.add(k)
    if dele: continue
    l[3] = quotes(l[3]); lines.append(l)
miss = set(FX) - used
assert not miss, miss
paras = []; cen = []
prev = None
CAP = lambda t: t.isupper() and len(t) > 3
refs = []
for n, ind, top, t in lines:
    t = t.strip()
    if n >= 94 and re.fullmatch(r'Section \d+', t): refs.append(t); continue
    c = ind > 250
    new = prev is None or c or prev[1] > 250 or CAP(t) or CAP(prev[3])
    if not new and ind > 15 and (MARK.match(t) or (ind < 70 and re.search(r'[.;:—]$', prev[3]))): new = True
    if new: paras.append(t); cen.append(c or CAP(t))
    else:
        p = paras[-1]
        if re.search(r'[A-Za-z]-$', p) and re.match(r'[a-z]', t):
            paras[-1] = p[:-1] + t           # end-of-line hyphen before a lower-case letter: a split word
        elif re.search(r'[A-Za-z]-$', p) and re.match(r'[A-Z]', t): paras[-1] = p + t
        else: paras[-1] = p + ' ' + t
    prev = (n, ind, top, t)
files = {}; heads = []; cur = 'preamble'; body = {'preamble': []}; exp = 1
for p, c in zip(paras, cen):
    m = re.match(r'^(\d{1,3})[.,]?(—|\s)', p)
    if p.startswith('SCHEDULE') and exp > 124:
        cur = 'sch' + re.match(r'SCHEDULE (\d)', p).group(1); body[cur] = [refs.pop(0), p]; continue
    if m and int(m.group(1)) == exp and not str(cur).startswith('sch'):
        cur = exp; exp += 1; body[cur] = heads + [arr[cur]] + [p]; heads = []; continue
    if re.match(r'\(a\) \d{4} c\. \d+\.$', p): c = False
    if c:
        if re.fullmatch(r'Par[tT] (\d|[IV]+)', p) or sum(ch.isupper() for ch in p) > 0.8 * sum(ch.isalpha() for ch in p): p = p.upper()
    if c and not str(cur).startswith('sch') and (exp > 1 or p.startswith('CHAPTER') or heads):
        heads.append(p); continue
    body[cur].append(p)
assert not heads, (exp, heads[:3])
os.makedirs(OUT, exist_ok=True)
for k, v in body.items():
    if k == 'preamble': name, h = 'preamble.md', 'Preamble'
    elif isinstance(k, int): name, h = f'section-{k:03d}.md', f'Section {k}'
    else: name, h = f'schedule-{k[3:]}.md', f'Schedule {k[3:]} to the Constitution'
    open(f'{OUT}/{name}', 'w', encoding='utf-8', newline='\n').write(f'# {h}\n\n' + '\n\n'.join(v) + '\n')
print(len(body), 'files; sections', exp - 1)
