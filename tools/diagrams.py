"""Tiny diagram DSLs -> inline SVG (styled by page CSS, so light/dark both work).

```arch
title: 高階架構
Client {client}
---
api: API Gateway {gw}
---
w: Write Service | r: Read Service
---
db: Postgres {db} | cache: Redis {cache}
>>
Client -> api : HTTPS
api -> w
w -> db
r ..> cache : async
```
Rows separated by '---'; nodes in a row separated by '|'.
Node: [id:] Label [/ sublabel] [{kind}]   kinds: client svc db cache queue blob lb ext note
Edges after '>>':  a -> b [: label]   a <-> b   a ..> b (dashed)   a -- b (no arrow)

```seq
title: ...
participants: C=Client, S=Booking Service, R=Redis
C -> S : POST /bookings
S -> R : SET NX
R --> S : OK          (dashed = response)
S -> S : self call
note S : text
```
"""
import html, math, re

def tw(s, size=13):
    """approx text width in px"""
    w = 0
    for ch in s:
        o = ord(ch)
        if o > 0x2e80: w += size * 1.0
        elif ch in 'il.,:;|!\'` ': w += size * 0.32
        elif ch.isupper() or ch in 'mwMW@': w += size * 0.68
        else: w += size * 0.56
    return w

def esc(s): return html.escape(s, quote=True)

KIND_CLS = {'client','svc','db','cache','queue','blob','lb','ext','note','gw','worker'}

def parse_node(tok):
    tok = tok.strip()
    kind = 'svc'
    m = re.search(r'\{(\w+)\}\s*$', tok)
    if m:
        kind = m.group(1); tok = tok[:m.start()].strip()
    nid = None
    m = re.match(r'^([A-Za-z_][\w]*)\s*:\s*(.+)$', tok)
    if m:
        nid, tok = m.group(1), m.group(2)
    if '/' in tok and not tok.startswith('/'):
        label, sub = [x.strip() for x in tok.split('/', 1)]
    else:
        label, sub = tok, ''
    if nid is None: nid = label
    return dict(id=nid, label=label, sub=sub, kind=kind)

def node_shape(n):
    x, y, w, h, k = n['x'], n['y'], n['w'], n['h'], n['kind']
    cls = f'n n-{k}'
    out = []
    if k == 'db':
        ry = 7
        out.append(f'<path class="{cls}" d="M{x},{y+ry} a{w/2},{ry} 0 0,1 {w},0 v{h-2*ry} a{w/2},{ry} 0 0,1 {-w},0 z"/>')
        out.append(f'<path class="{cls} n-line" d="M{x},{y+ry} a{w/2},{ry} 0 0,0 {w},0" fill="none"/>')
    elif k == 'queue':
        out.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/>')
        for i in range(1, 4):
            xx = x + w - 8 * i
            out.append(f'<line class="n-line" x1="{xx}" y1="{y+4}" x2="{xx}" y2="{y+h-4}"/>')
    elif k == 'client':
        out.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}"/>')
    elif k == 'blob':
        out.append(f'<path class="{cls}" d="M{x},{y} h{w-12} l12,12 v{h-12} h{-w} z"/>')
    elif k == 'note':
        out.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="2" stroke-dasharray="4 3"/>')
    else:
        out.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
    cx = x + w / 2
    if n['sub']:
        out.append(f'<text class="t" x="{cx}" y="{y+h/2-3}">{esc(n["label"])}</text>')
        out.append(f'<text class="tsub" x="{cx}" y="{y+h/2+13}">{esc(n["sub"])}</text>')
    else:
        out.append(f'<text class="t" x="{cx}" y="{y+h/2+5}">{esc(n["label"])}</text>')
    return ''.join(out)

def clip(n, tx, ty):
    """point on rect border of n toward (tx,ty)"""
    cx, cy = n['x'] + n['w'] / 2, n['y'] + n['h'] / 2
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0: return cx, cy
    sx = (n['w'] / 2 + 3) / abs(dx) if dx else 1e9
    sy = (n['h'] / 2 + 3) / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s

def render_arch(src):
    title = None
    lines = src.strip('\n').split('\n')
    rows = [[]]; edges = []; mode = 'nodes'
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith('#'): continue
        if s.startswith('title:'): title = s[6:].strip(); continue
        if s == '>>': mode = 'edges'; continue
        if mode == 'nodes':
            if s == '---': rows.append([]); continue
            for tok in s.split('|'):
                rows[-1].append(parse_node(tok))
        else:
            m = re.match(r'^(.+?)\s*(<->|\.\.>|->|--)\s*(.+?)(?:\s*:\s*(.+))?$', s)
            if m: edges.append((m.group(1).strip(), m.group(2), m.group(3).strip(), (m.group(4) or '').strip()))
    rows = [r for r in rows if r]
    rowh = 54; rowgap = 62
    byid = {}
    for r in rows:
        for n in r:
            byid[n['id']] = n; byid.setdefault(n['label'], n)
            n['w'] = max(92, max(tw(n['label'], 14), tw(n['sub'], 12)) + 28)
            n['h'] = rowh if n['sub'] else 44
    # same-row labelled edges need wider gaps
    rowgapx = []
    for r in rows:
        ids = {id(n) for n in r}; g = 30
        for a, op, b, lab in edges:
            if a in byid and b in byid and id(byid[a]) in ids and id(byid[b]) in ids and lab:
                g = max(g, tw(lab, 12) + 22)
        rowgapx.append(g)
    W = max(400, max(sum(n['w'] for n in r) + rowgapx[i] * (len(r) - 1) for i, r in enumerate(rows)) + 32)
    rowof = {id(n): i for i, r in enumerate(rows) for n in r}
    if any(a in byid and b in byid and abs(rowof[id(byid[a])] - rowof[id(byid[b])]) > 1 for a, op, b, lab in edges):
        W += 70
    nodes = byid
    for ri, r in enumerate(rows):
        total = sum(n['w'] for n in r)
        free = W - 32 - total
        gap = free / (len(r) - 1) if len(r) > 1 else 0
        gap = min(gap, max(rowgapx[ri], 60))
        span = total + gap * (len(r) - 1)
        x = (W - span) / 2
        y = 16 + ri * (rowh + rowgap)
        for n in r:
            n['x'] = round(x, 1); n['y'] = y + (rowh - n['h']) / 2
            x += n['w'] + gap
    H = 16 + len(rows) * (rowh + rowgap) - rowgap + 16
    parts = []
    labels = []
    for a, op, b, lab in edges:
        if a not in nodes or b not in nodes:
            raise ValueError(f'arch edge refers to unknown node: {a} {op} {b}')
        na, nb = nodes[a], nodes[b]
        ax, ay = na['x'] + na['w'] / 2, na['y'] + na['h'] / 2
        bx, by = nb['x'] + nb['w'] / 2, nb['y'] + nb['h'] / 2
        cls = 'e' + (' dash' if op == '..>' else '')
        me = '' if op == '--' else ' marker-end="url(#ah)"'
        ms = ' marker-start="url(#ahs)"' if op == '<->' else ''
        row_a = next(i for i, r in enumerate(rows) if na in r)
        row_b = next(i for i, r in enumerate(rows) if nb in r)
        between = []
        if row_a == row_b:
            lo, hi = sorted([ax, bx])
            between = [n for n in rows[row_a] if lo < n['x'] + n['w'] / 2 < hi]
        blockers = []; side_off = 0
        if abs(row_a - row_b) > 1:
            lo, hi = sorted([row_a, row_b])
            for rr in rows[lo + 1:hi]:
                for n in rr:
                    for t in [i / 40 for i in range(41)]:
                        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                        if n['x'] - 6 <= px <= n['x'] + n['w'] + 6 and n['y'] - 4 <= py <= n['y'] + n['h'] + 4:
                            blockers.append(n); break
        if blockers:
            # route around intermediate rows along the nearer outer side
            lo, hi = sorted([row_a, row_b])
            inner = [n for rr in rows[lo + 1:hi] for n in rr]
            left_edge = min(n['x'] for n in inner) - 22
            right_edge = max(n['x'] + n['w'] for n in inner) + 22
            avgx = (ax + bx) / 2
            go_left = abs(avgx - left_edge) <= abs(avgx - right_edge)
            cx = left_edge if go_left else right_edge
            cx = max(6, min(W - 6, cx))
            down = row_b > row_a
            y1 = (na['y'] + na['h'] + 2) if down else (na['y'] - 2)
            g1 = y1 + (14 if down else -14)
            y2 = (nb['y'] - 3) if down else (nb['y'] + nb['h'] + 3)
            g2 = y2 + (-14 if down else 14)
            parts.append(f'<path class="{cls}" stroke-linejoin="round" d="M{ax:.1f},{y1:.1f} V{g1:.1f} H{cx:.1f} V{g2:.1f} H{bx:.1f} V{y2:.1f}"{me}{ms}/>')
            mx, my = cx, (g1 + g2) / 2
            side_off = (-1 if go_left else 1)
        elif between:
            # arc below the row to avoid crossing intermediate nodes
            x1, y1 = ax, na['y'] + na['h'] + 2; x2, y2 = bx, nb['y'] + nb['h'] + 2
            cy = max(na['y'] + na['h'], nb['y'] + nb['h']) + 40
            parts.append(f'<path class="{cls}" d="M{x1:.1f},{y1:.1f} C{x1:.1f},{cy:.1f} {x2:.1f},{cy:.1f} {x2:.1f},{y2+4:.1f}"{me}{ms}/>')
            mx, my = (x1 + x2) / 2, cy - 8
            H = max(H, cy + 6)
        else:
            x1, y1 = clip(na, bx, by); x2, y2 = clip(nb, ax, ay)
            off = 0
            if any(e[0] == b and e[2] == a for e in edges):
                off = 7
            if off:
                dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
                nx, ny = -dy / L, dx / L
                x1 += nx * off; y1 += ny * off; x2 += nx * off; y2 += ny * off
            parts.append(f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{me}{ms}/>')
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if off:
                mx += nx * 12; my += ny * 12
        if lab:
            lw = tw(lab, 12) + 10
            if blockers: mx, my = (cx + bx) / 2, g2
            mx = max(lw / 2 + 3, min(W - lw / 2 - 3, mx))
            labels.append(f'<rect class="lb" x="{mx-lw/2:.1f}" y="{my-9.5:.1f}" width="{lw:.1f}" height="18" rx="3"/><text class="tl" x="{mx:.1f}" y="{my+4.5:.1f}">{esc(lab)}</text>')
    shapes = [node_shape(n) for r in rows for n in r]
    return wrap_svg(W, H, ''.join(parts) + ''.join(shapes) + ''.join(labels), title)

def wrap_svg(W, H, body, title):
    defs = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" class="ahp"/></marker>'
            '<marker id="ahs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" class="ahp"/></marker></defs>')
    aria = esc(title or '架構圖')
    hint = '<span class="dg-hint">← 圖較寬，可左右滑動 →</span>' if W * 0.78 > 345 else ''
    cap = f'<figcaption>{esc(title or "")}{hint}</figcaption>' if (title or hint) else ''
    style = f'min-width:{min(W*0.78, 640):.0f}px;max-width:{W*1.15:.0f}px'
    return (f'<figure class="dg"><div class="dgs"><svg viewBox="0 0 {W:.0f} {H:.0f}" style="{style}" role="img" aria-label="{aria}" xmlns="http://www.w3.org/2000/svg">'
            f'{defs}{body}</svg></div>{cap}</figure>')

def wrap_lines(s, maxw, size):
    out = []; cur = ''
    for tok in re.findall(r'[\u2e80-\uffff]|[^\s\u2e80-\uffff]+\s*|\s+', s):
        if tw(cur + tok, size) > maxw and cur.strip():
            out.append(cur.rstrip()); cur = tok.lstrip()
        else:
            cur += tok
    if cur.strip(): out.append(cur.rstrip())
    return out or ['']

def render_seq(src):
    title = None; parts_def = []; steps = []
    for ln in src.strip('\n').split('\n'):
        s = ln.strip()
        if not s or s.startswith('#'): continue
        if s.startswith('title:'): title = s[6:].strip(); continue
        if s.startswith('participants:'):
            for p in s[13:].split(','):
                p = p.strip()
                if '=' in p: k, v = p.split('=', 1)
                else: k, v = p, p
                parts_def.append((k.strip(), v.strip()))
            continue
        m = re.match(r'^note\s+(\S+)\s*:\s*(.+)$', s)
        if m: steps.append(('note', m.group(1), None, m.group(2))); continue
        m = re.match(r'^(\S+)\s*(-->|->)\s*(\S+)\s*:\s*(.+)$', s)
        if m: steps.append(('msg', m.group(1), m.group(3), m.group(4), m.group(2))); continue
        raise ValueError('bad seq line: ' + s)
    n = len(parts_def)
    colw = max(130, max(tw(v, 13) + 26 for k, v in parts_def))
    W = colw * n + 20
    xs = {k: 10 + colw * i + colw / 2 for i, (k, v) in enumerate(parts_def)}
    body = []
    top = 12; hh = 36
    for k, v in parts_def:
        w = min(colw - 10, max(80, tw(v, 13) + 20))
        body.append(f'<rect class="n n-svc" x="{xs[k]-w/2:.1f}" y="{top}" width="{w:.1f}" height="{hh}" rx="6"/>'
                    f'<text class="t" x="{xs[k]:.1f}" y="{top+hh/2+5}">{esc(v)}</text>')
    y = top + hh + 26
    items = []
    for st in steps:
        if st[0] == 'note':
            x = xs[st[1]]; w = min(max(colw * 1.8, 220), W - 8)
            lines = wrap_lines(st[3], w - 16, 12)
            h = 8 + 16 * len(lines)
            x0 = max(4, min(W - w - 4, x - w / 2))
            t = ''.join(f'<text class="tn" x="{x0+8:.1f}" y="{y+16+16*i:.1f}">{esc(l)}</text>' for i, l in enumerate(lines))
            items.append(f'<rect class="n n-note" x="{x0:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="3"/>{t}')
            y += h + 28
        else:
            _, a, b, lab, op = st
            dash = ' dash' if op == '-->' else ''
            if a == b:
                x = xs[a]
                lines = wrap_lines(lab, colw * 0.9, 12)
                for i, l in enumerate(lines):
                    items.append(f'<text class="tl tlft" x="{x+30:.1f}" y="{y+i*15:.1f}">{esc(l)}</text>')
                y2 = y + 6 + 15 * (len(lines) - 1)
                items.append(f'<path class="e{dash}" d="M{x},{y2-2} h24 v18 h-22" fill="none" marker-end="url(#ah)"/>')
                y = y2 + 34
            else:
                x1, x2 = xs[a], xs[b]
                span = abs(x2 - x1) - 10
                lines = wrap_lines(lab, max(span, 90), 12)
                ly = y + 15 * (len(lines) - 1)
                for i, l in enumerate(lines):
                    items.append(f'<text class="tl" x="{(x1+x2)/2:.1f}" y="{ly-6-15*(len(lines)-1-i):.1f}">{esc(l)}</text>')
                d = 1 if x2 > x1 else -1
                items.append(f'<line class="e{dash}" x1="{x1+3*d:.1f}" y1="{ly}" x2="{x2-3*d:.1f}" y2="{ly}" marker-end="url(#ah)"/>')
                y = ly + 30
    H = y + 6
    for k, v in parts_def:
        body.insert(0, f'<line class="life" x1="{xs[k]:.1f}" y1="{top+hh}" x2="{xs[k]:.1f}" y2="{H-4}"/>')
    return wrap_svg(W, H, ''.join(body) + ''.join(items), title)
