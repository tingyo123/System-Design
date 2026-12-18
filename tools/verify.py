#!/usr/bin/env python3
"""Verify the generated notes package.

usage: verify.py [OUT_DIR]   (default: ../out/System-Design-Notes)
Prints a human-readable report and writes verify-result.json next to index.html.
Exit code 0 = all hard checks passed, 1 = at least one failure.
"""
import os, re, sys, json, html as htmlmod
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlparse, parse_qs, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from meta import EPISODES, relpath

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'System-Design-Notes')
DUR = {}
for l in open(os.path.join(ROOT, 'data', 'index.tsv'), encoding='utf-8').read().strip().split('\n')[1:]:
    e, t, s = l.split('\t'); DUR[int(e)] = int(s)

# segment starts of the compacted transcripts (compact/pNN.txt); every timestamp link should point at one
SEG = {}
_cdir = os.path.join(ROOT, 'compact')
if os.path.isdir(_cdir):
    for _e in range(1, 41):
        _f = os.path.join(_cdir, f'p{_e:02d}.txt')
        if os.path.isfile(_f):
            SEG[_e] = {int(m.group(1)) * 60 + int(m.group(2)) for m in re.finditer(r'^\[(\d+):(\d\d)\]', open(_f, encoding='utf-8').read(), re.M)}

NAME_RE = re.compile(r'^(youtube|premium)/\d{2}-[a-z0-9-]+\.html$')
REQUIRED_SECTIONS = ['可遷移的設計思維', '相關集數', '面試前速查']


class Collect(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.srcs, self.scripts, self.ext_links = set(), [], [], 0, []
        self.h2, self._in_h2, self.stack_err = [], False, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if tag == 'script': self.scripts += 1
        if tag == 'a' and 'href' in a: self.hrefs.append(a['href'])
        for k in ('src', 'data', 'poster'):
            if k in a: self.srcs.append(a[k])
        if tag == 'link' and 'href' in a: self.srcs.append(a['href'])
        if tag == 'h2': self._in_h2 = True; self.h2.append('')

    def handle_endtag(self, tag):
        if tag == 'h2': self._in_h2 = False

    def handle_data(self, d):
        if self._in_h2: self.h2[-1] += d


def check_page(rel, html, ep=None, cache=None):
    errs, warns, info = [], [], {}
    p = Collect(); p.feed(html)
    if p.scripts: errs.append(f'contains {p.scripts} <script> tag(s)')
    for s in p.srcs:
        if re.match(r'^(https?:)?//', s): errs.append(f'external resource: {s}')
    for m in re.finditer(r'url\(\s*[\'"]?((?:https?:)?//[^)\'"]+)', html):
        errs.append(f'external CSS url(): {m.group(1)}')
    if '@import' in html: errs.append('CSS @import found')
    # links
    base = os.path.dirname(rel)
    ts_bad, ts_n = [], 0
    for h in p.hrefs:
        if h.startswith(('http://', 'https://')):
            u = urlparse(h)
            if 'bilibili.com' in u.netloc and 't' in parse_qs(u.query):
                ts_n += 1
                q = parse_qs(u.query); pn = int(q.get('p', ['0'])[0]); t = int(q['t'][0])
                if ep and pn != ep: ts_bad.append(f'p={pn} on EP{ep:02d}')
                if pn in DUR and t > DUR[pn]: ts_bad.append(f'p={pn} t={t} > {DUR[pn]}')
                if pn in SEG and t not in SEG[pn]: ts_bad.append(f'p={pn} t={t} is not a transcript segment start')
            continue
        if h.startswith(('mailto:', 'javascript:')):
            errs.append(f'bad href scheme: {h}'); continue
        path, _, frag = h.partition('#')
        target = os.path.normpath(os.path.join(base, unquote(path))) if path else rel
        full = os.path.join(OUT, target)
        if not os.path.isfile(full):
            errs.append(f'broken link: {h}'); continue
        if frag:
            ids = cache.get(target) if cache is not None else None
            if ids is None:
                q = Collect(); q.feed(open(full, encoding='utf-8').read()); ids = q.ids
                if cache is not None: cache[target] = ids
            if unquote(frag) not in ids: errs.append(f'missing anchor: {h}')
    if ts_bad: errs += [f'timestamp out of range: {x}' for x in ts_bad]
    # svgs well-formed
    svgs = re.findall(r'<svg\b.*?</svg>', html, flags=re.S)
    for i, s in enumerate(svgs):
        try: ET.fromstring(s)
        except ET.ParseError as e: errs.append(f'svg #{i} not well-formed: {e}')
    info.update(timestamps=ts_n, diagrams=html.count('<figure class="dg"'), xrefs=html.count('class="xref"'),
                svgs=len(svgs), bytes=len(html.encode('utf-8')))
    if 'prefers-color-scheme' not in html or 'theme-toggle' not in html: errs.append('dark mode CSS/toggle missing')
    if 'name="viewport"' not in html: errs.append('viewport meta missing')
    for ph in ('TODO', 'TBD', 'lorem ipsum', '[[', ']]', '[@'):
        if ph in re.sub(r'<pre.*?</pre>|<code.*?</code>', '', html, flags=re.S): warns.append(f'placeholder/unprocessed token: {ph}')
    if ep:
        if info['diagrams'] < 1: errs.append('no diagram')
        if info['xrefs'] < 3: errs.append(f'only {info["xrefs"]} cross-links')
        need = min(20, DUR.get(ep, 1200) // 60)
        if ts_n < need: warns.append(f'only {ts_n} timestamps (expected >= {need} for a {DUR.get(ep,0)//60}-min video)')
        h2 = ' | '.join(p.h2)
        for sec in REQUIRED_SECTIONS:
            if sec not in h2: errs.append(f'missing section: {sec}')
        en = EPISODES[ep][0]
        head = html[:html.find('</header>')]
        for need, label in ((f'EP {ep:02d}', 'episode number'), (htmlmod.escape(en.split(':')[0][:20]), 'English title'),
                            ('bilibili.com/video/BV1C6kRzQEdq', 'video link')):
            if need not in head: errs.append(f'header missing {label}')
        if ('YouTube' if ep <= 26 else 'Premium') not in head: errs.append('header missing series')
        if not re.search(r'\d+:\d{2}', head): errs.append('header missing duration')
        if not NAME_RE.match(rel): errs.append(f'file name pattern: {rel}')
    return errs, warns, info


def main():
    results, nerr, nwarn, cache = {}, 0, 0, {}
    pages = [('index.html', None)] + [(relpath(ep), ep) for ep in range(1, 41)]
    for rel, ep in pages:
        full = os.path.join(OUT, rel)
        if not os.path.isfile(full):
            results[rel] = {'errors': ['file missing'], 'warnings': [], 'info': {}}; nerr += 1; continue
        e, w, i = check_page(rel, open(full, encoding='utf-8').read(), ep, cache)
        results[rel] = {'errors': e, 'warnings': w, 'info': i}; nerr += len(e); nwarn += len(w)
    # progress.json
    prog_path = os.path.join(OUT, 'progress.json')
    prog = json.load(open(prog_path, encoding='utf-8')) if os.path.isfile(prog_path) else {}
    pdone = prog.get('done')
    if pdone != 40: nerr += 1; results['progress.json'] = {'errors': [f'done={pdone}'], 'warnings': [], 'info': {}}
    # stray files
    allowed = {p for p, _ in pages} | {'progress.json', 'verify-result.json', 'README.md', 'VERIFICATION.md'}
    stray = []
    for d, _, fs in os.walk(OUT):
        for f in fs:
            r = os.path.relpath(os.path.join(d, f), OUT)
            if r not in allowed and not r.startswith('_source' + os.sep): stray.append(r)
    tot = {k: sum(v['info'].get(k, 0) for v in results.values()) for k in ('timestamps', 'diagrams', 'xrefs', 'bytes')}
    summary = {'pages_checked': len(pages), 'errors': nerr, 'warnings': nwarn, 'stray_files': stray, 'totals': tot}
    json.dump({'summary': summary, 'pages': results}, open(os.path.join(OUT, 'verify-result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(f"pages={len(pages)} errors={nerr} warnings={nwarn} stray={stray}")
    print(f"totals: {tot}")
    for rel, r in results.items():
        for e in r['errors']: print(f'  ERROR {rel}: {e}')
        for w in r['warnings']: print(f'  warn  {rel}: {w}')
    sys.exit(1 if nerr else 0)


if __name__ == '__main__':
    main()
