#!/usr/bin/env python3
"""Build standalone HTML notes from src/NN.md.

usage: build.py [NN ...]   (no args = all existing sources) ; always rebuilds index.html + progress.json
"""
import sys, os, re, json, html, datetime
import markdown
from markdown.extensions.toc import slugify_unicode
sys.path.insert(0, os.path.dirname(__file__))
from meta import EPISODES, TYPE_LABEL, series, relpath, video_url
from diagrams import render_arch, render_seq
from style import CSS

ROOT = os.environ.get('SD_ROOT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = f'{ROOT}/src'
OUT = os.environ.get('SD_OUT', f'{ROOT}/out/System-Design-Notes')
PROG = f'{OUT}/progress.json'

IDX = {}
for l in open(f'{ROOT}/data/index.tsv', encoding='utf-8').read().strip().split('\n')[1:]:
    e, t, s = l.split('\t'); IDX[int(e)] = (t, int(s))

def fmt_dur(s):
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f'{h}:{m:02d}:{sec:02d}' if h else f'{m}:{sec:02d}'

def esc(s): return html.escape(s, quote=True)

def parse_front(text):
    meta = {}; lines = text.split('\n'); i = 0
    while i < len(lines) and lines[i].strip() != '---':
        if ':' in lines[i]:
            k, v = lines[i].split(':', 1); meta[k.strip()] = v.strip()
        i += 1
    return meta, '\n'.join(lines[i + 1:])

def link_to(from_ep, to_ep, text=None):
    """relative link from one episode page (or index if from_ep is None)"""
    p = relpath(to_ep)
    href = p if from_ep is None else '../' + p
    t, s, _ = EPISODES[to_ep]
    label = text or f'EP{to_ep:02d} {t}'
    return f'<a class="xref" href="{href}">{esc(label)}</a>'

def preprocess(ep, body, stash):
    def dg(m):
        kind, code = m.group(1), m.group(2)
        svg = render_arch(code) if kind == 'arch' else render_seq(code)
        key = f'DGPH{len(stash)}X'
        stash[key] = svg
        return f'\n{key}\n'
    body = re.sub(r'^```(arch|seq)\s*\n(.*?)\n```\s*$', dg, body, flags=re.S | re.M)
    dur = IDX[ep][1]
    stamps = []
    def ts(m):
        a = [int(x) for x in m.group(1).split(':')]
        sec = a[0] * 60 + a[1] if len(a) == 2 else a[0] * 3600 + a[1] * 60 + a[2]
        if sec > dur: raise ValueError(f'EP{ep}: timestamp {m.group(1)} beyond duration')
        stamps.append(sec)
        return f'<a class="ts" href="{esc(video_url(ep, sec))}" title="在 Bilibili 從 {m.group(1)} 開始播放">▶ {m.group(1)}</a>'
    body = re.sub(r'\[@(\d+:\d{2}(?::\d{2})?)\]', ts, body)
    def xr(m):
        to = int(m.group(1)); return link_to(ep, to, m.group(2))
    body = re.sub(r'\[\[(\d{1,2})(?:\|([^\]]+))?\]\]', xr, body)
    return body, stamps

def postprocess(h, stash):
    for k, v in stash.items():
        h = h.replace(f'<p>{k}</p>', v).replace(k, v)
    h = re.sub(r'<table>', '<div class="tw"><table>', h)
    h = h.replace('</table>', '</table></div>')
    return h

def toc_html(tokens, depth=0):
    if not tokens: return ''
    out = ['<ol>']
    for t in tokens:
        if t['level'] > 3: continue
        out.append(f'<li><a href="#{t["id"]}">{t["name"]}</a>')
        kids = [c for c in t.get('children', []) if c['level'] <= 3]
        if kids and depth < 1: out.append(toc_html(kids, depth + 1))
        out.append('</li>')
    out.append('</ol>')
    return ''.join(out)

THEME = ('<input type="checkbox" id="theme-toggle" class="sr" aria-label="切換深色/淺色模式">')

def page(title, head_html, toc, content, foot, depth):
    up = '../' * depth
    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>{esc(title)}</title>
<style>{CSS}</style>
</head>
<body>
{THEME}
<div class="app">
<label for="theme-toggle" class="theme-btn" title="切換深色/淺色">◐</label>
{head_html}
<div class="layout">
{toc}
<main class="content" id="top-content">
{content}
</main>
</div>
{foot}
</div>
</body>
</html>
'''

LEGEND = ('<p class="legend"><span class="lg lg-video">影片內容</span><span class="lg lg-add">補充延伸</span>'
          '<span class="lg lg-fix">更正／勘誤</span><span class="lg lg-interview">面試要點</span>'
          '<span class="lg lg-warn">常見誤區</span> <span class="lg-note">▶ 時間點可直接跳到原影片；未加框的正文為依影片整理的內容，補充處另行標示。</span></p>')

def build_episode(ep):
    text = open(f'{SRC}/{ep:02d}.md', encoding='utf-8').read()
    meta, body = parse_front(text)
    stash = {}
    body, stamps = preprocess(ep, body, stash)
    md = markdown.Markdown(extensions=['tables', 'fenced_code', 'admonition', 'toc', 'attr_list', 'md_in_html', 'sane_lists', 'def_list'],
                           extension_configs={'toc': {'slugify': slugify_unicode, 'toc_depth': '2-3'}})
    h = md.convert(body)
    h = postprocess(h, stash)
    en, slug, typ = EPISODES[ep]
    zh, secs = IDX[ep]
    zh = zh.replace('(Premium) ', '')
    sdir, sname = series(ep)
    vlink = video_url(ep)
    head = f'''<header class="hero">
<nav class="crumbs"><a href="../index.html">← 筆記索引</a> <span>/</span> <span>{sname}</span></nav>
<div class="ep-badge">EP {ep:02d}<span class="type type-{typ}">{TYPE_LABEL[typ]}</span></div>
<h1>{esc(en)}</h1>
<p class="zh-title">{esc(zh)}</p>
<dl class="meta">
<div><dt>系列</dt><dd>System Design in a Hurry · {sname}</dd></div>
<div><dt>時長</dt><dd>{fmt_dur(secs)}</dd></div>
<div><dt>來源</dt><dd>Hello Interview（Bilibili 轉載）</dd></div>
<div><dt>原影片</dt><dd><a href="{esc(vlink)}">Bilibili 第 {ep} 集 ↗</a></dd></div>
</dl>
{f'<p class="lede">{esc(meta["summary"])}</p>' if meta.get('summary') else ''}
</header>'''
    toks = md.toc_tokens
    inner = toc_html(toks)
    toc = (f'<nav class="toc-side" aria-label="章節導覽"><p class="toc-h">章節導覽</p>{inner}</nav>'
           f'<details class="toc-mobile"><summary>章節導覽</summary>{inner}</details>')
    prev_ep, next_ep = ep - 1, ep + 1
    pn = []
    pn.append(link_to(ep, prev_ep, f'← EP{prev_ep:02d} {EPISODES[prev_ep][0]}') if prev_ep >= 1 else '<span></span>')
    pn.append(link_to(ep, next_ep, f'EP{next_ep:02d} {EPISODES[next_ep][0]} →') if next_ep <= 40 else '<span></span>')
    foot = f'''<footer class="foot">
<div class="pn">{pn[0]}{pn[1]}</div>
<p><a href="#top-content">↑ 回到頂端</a> · <a href="../index.html">筆記索引</a> · 內容依 Hello Interview 影片逐字稿整理，補充與更正處已標示。</p>
</footer>'''
    content = LEGEND + h
    full = page(f'EP{ep:02d} {en} — System Design 筆記', head, toc, content, foot, 1)
    path = f'{OUT}/{relpath(ep)}'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(full)
    plain = re.sub(r'<[^>]+>', '', h)
    stats = dict(chars=len(re.sub(r'\s', '', plain)), timestamps=len(stamps), diagrams=h.count('<figure class="dg"'),
                 xrefs=h.count('class="xref"'), sections=len(toks))
    return meta, stats

def build_index(prog):
    body = open(f'{SRC}/index.md', encoding='utf-8').read() if os.path.exists(f'{SRC}/index.md') else ''
    stash = {}
    def xr(m): return link_to(None, int(m.group(1)), m.group(2))
    body = re.sub(r'\[\[(\d{1,2})(?:\|([^\]]+))?\]\]', xr, body)
    md = markdown.Markdown(extensions=['tables', 'admonition', 'toc', 'attr_list', 'md_in_html', 'sane_lists'],
                           extension_configs={'toc': {'slugify': slugify_unicode}})
    intro = postprocess(md.convert(body), stash)
    cards = {}
    for ep in range(1, 41):
        en, slug, typ = EPISODES[ep]; zh, secs = IDX[ep]; zh = zh.replace('(Premium) ', '')
        st = prog['episodes'].get(f'{ep:02d}', {})
        done = st.get('status') == 'done'
        summ = esc(st.get('summary', ''))
        title = f'<a href="{relpath(ep)}">{esc(en)}</a>' if done else f'<span>{esc(en)}</span>'
        badge = '' if done else '<span class="pending">尚未完成</span>'
        cards.setdefault(series(ep)[0], []).append(
            f'<li class="card{"" if done else " is-pending"}"><div class="card-top"><span class="ep-no">EP {ep:02d}</span>'
            f'<span class="type type-{typ}">{TYPE_LABEL[typ]}</span><span class="dur">{fmt_dur(secs)}</span>{badge}</div>'
            f'<h3>{title}</h3><p class="zh">{esc(zh)}</p>{f"<p class=summ>{summ}</p>" if summ else ""}</li>')
    ndone = sum(1 for v in prog['episodes'].values() if v.get('status') == 'done')
    content = f'''{intro}
<h2 id="youtube">YouTube 系列（EP 01–26）</h2>
<ul class="cards">{''.join(cards['youtube'])}</ul>
<h2 id="premium">Premium 系列（EP 27–40）</h2>
<ul class="cards">{''.join(cards['premium'])}</ul>'''
    head = f'''<header class="hero">
<div class="ep-badge">筆記索引</div>
<h1>System Design in a Hurry</h1>
<p class="zh-title">系統設計面試筆記知識庫 · Hello Interview 40 集</p>
<dl class="meta"><div><dt>進度</dt><dd>{ndone} / 40 集完成</dd></div>
<div><dt>原合集</dt><dd><a href="{esc(video_url(1).split('?')[0])}">Bilibili BV1C6kRzQEdq ↗</a></dd></div></dl>
</header>'''
    toks = md.toc_tokens + [{'level': 2, 'id': 'youtube', 'name': 'YouTube 系列', 'children': []},
                            {'level': 2, 'id': 'premium', 'name': 'Premium 系列', 'children': []}]
    inner = toc_html(toks)
    toc = (f'<nav class="toc-side" aria-label="章節導覽"><p class="toc-h">導覽</p>{inner}</nav>'
           f'<details class="toc-mobile"><summary>導覽</summary>{inner}</details>')
    foot = '<footer class="foot"><p>所有頁面皆為獨立 HTML，可離線開啟；連結使用相對路徑。</p></footer>'
    open(f'{OUT}/index.html', 'w', encoding='utf-8').write(page('System Design in a Hurry — 筆記索引', head, toc, content, foot, 0))

def main():
    os.makedirs(OUT, exist_ok=True)
    prog = json.load(open(PROG, encoding='utf-8')) if os.path.exists(PROG) else {'episodes': {}}
    for ep in range(1, 41):
        e = prog['episodes'].setdefault(f'{ep:02d}', {})
        e.setdefault('status', 'pending')
        e['title'] = EPISODES[ep][0]; e['file'] = relpath(ep); e['type'] = EPISODES[ep][2]
    eps = [int(a) for a in sys.argv[1:]] or [ep for ep in range(1, 41) if os.path.exists(f'{SRC}/{ep:02d}.md')]
    for ep in eps:
        meta, stats = build_episode(ep)
        e = prog['episodes'][f'{ep:02d}']
        e['status'] = 'done' if meta.get('status', 'done') == 'done' else meta.get('status')
        e['summary'] = meta.get('summary', '')
        e['stats'] = stats
        e['built_at'] = datetime.datetime.now().isoformat(timespec='seconds')
        print(f'EP{ep:02d}', e['status'], stats)
    prog['updated_at'] = datetime.datetime.now().isoformat(timespec='seconds')
    prog['done'] = sum(1 for v in prog['episodes'].values() if v['status'] == 'done')
    prog['resume_hint'] = '下一個未完成集數：' + next((k for k, v in sorted(prog['episodes'].items()) if v['status'] != 'done'), '無（全部完成）')
    build_index(prog)
    json.dump(prog, open(PROG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
