"""usage: order1978.py <ocr prefix> <out dir> [fixes.json]
Build constitution/constitution-order-1978/ from the OCR of the legislation.gov.uk scan of S.I. 1978/1901."""
import re, sys, json, os
sys.argv = [sys.argv[0]] + sys.argv[1:]
S = sys.argv[1]; OUT = sys.argv[2]
FIX = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else {}
def page(n): return open(f'{S}-p{n:03d}.txt', encoding='utf-8').read()
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())
HEAD = ['Discharge of Governor-General’s functions', 'Existing laws', 'Parliament', 'Ministers and Parliamentary Secretaries',
        'Office of Attorney-General', 'Existing public officers', 'Oaths', 'Supreme Court Order', 'Appeals Order',
        'Protection from inhuman treatment', 'Commonwealth citizen', 'Interpretation']
SEC = ['Citation and commencement', 'Revocation', 'Establishment of Constitution']
sides = {norm(h) for h in SEC + HEAD}
def blocks(t): return [b.strip('\n') for b in re.split(r'\n\s*\n', t) if b.strip()]
def join(b):
    s = re.sub(r'(\w)-\n([a-z])', r'\1\2', b)
    s = re.sub(r'-\n', '-', s)
    return re.sub(r'\s*\n\s*', ' ', s).strip()
def clean(bl):
    out = []
    for b in bl:
        if norm(b) in sides or norm(b.replace('-\n', '')) in sides or re.fullmatch(r'\d{1,3}', b.strip()) or b.strip() == 'Section 3':
            continue
        t = join(b)
        if out and t[:1].islower():
            out[-1] += ' ' + t
        else:
            out.append(t)
    return out
p3 = clean(blocks(page(3)))
sch = []
for n in range(96, 100): sch += clean(blocks(page(n)))
if sch and sch[0].startswith('SCHEDULE 2'): pass
txt = '\n'.join(p3 + ['@@'] + sch)
for a, b in FIX.items():
    assert txt.count(a) == 1, (a, txt.count(a)); txt = txt.replace(a, b)
p3, sch = [x.split('\n') for x in txt.split('\n@@\n')]
files = {}
i9 = next(i for i, b in enumerate(p3) if b.startswith('1.—(1)'))
files['preamble.md'] = '# Preamble\n\n' + '\n\n'.join(p3[4:i9]) + '\n'
cur = None; secs = {}
for b in p3[i9:]:
    m = re.match(r'(\d+)\.[ —]', b)
    if m and int(m.group(1)) <= 3 and (cur is None or int(m.group(1)) == cur + 1): cur = int(m.group(1)); secs[cur] = []
    if b.startswith('N. E. Leigh'): files['signature.md'] = '# Signature\n\n' + b + '\n'; cur = 99; continue
    if b.startswith('(a) 1967 c. 4.'): foot1 = b; continue
    secs.setdefault(cur, []).append(b)
for k in (1, 2, 3):
    files[f'section-{k:03d}.md'] = f'# Section {k}\n\n{SEC[k-1]}.\n\n' + '\n\n'.join(secs[k]) + '\n'
start = next(i for i, b in enumerate(sch) if b.startswith('1. Until such time'))
files['schedule-2/heading.md'] = '# Schedule 2 to the Order\n\n' + '\n\n'.join(sch[:start]) + '\n'
cur = 0; paras = {}
for b in sch[start:]:
    m = re.match(r'(\d+)\.[ —]', b)
    if m and int(m.group(1)) == cur + 1: cur += 1
    if b.startswith('(a) S.I. 1967/223'): foot2 = b; continue
    paras.setdefault(cur, []).append(b)
assert cur == 12, cur
for k in range(1, 13):
    files[f'schedule-2/paragraph-{k:02d}.md'] = f'# Paragraph {k}\n\n{HEAD[k-1]}.\n\n' + '\n\n'.join(paras[k]) + '\n'
files['footnotes.md'] = '# Footnotes\n\nOrder, preamble and section 2: ' + foot1 + '\n\nSchedule 2, paragraphs 8 and 9: ' + foot2 + '\n'
for f, t in files.items():
    p = os.path.join(OUT, f); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(t)
print(len(files), 'files')
