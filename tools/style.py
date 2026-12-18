LIGHT = """--bg:#fbfaf7;--bg2:#f2f0ea;--card:#ffffff;--fg:#1d1f23;--fg2:#4a4f57;--mut:#6b717b;--line:#dcd8cf;
--acc:#1f5fbf;--acc2:#0d7a6b;--code:#f0ede6;
--c-video:#2f6fd0;--b-video:#eef4fd;--c-add:#0d7a6b;--b-add:#eaf6f3;--c-fix:#c0392b;--b-fix:#fdf0ee;
--c-interview:#7b4bc4;--b-interview:#f4effc;--c-warn:#b7791f;--b-warn:#fdf6e9;--c-tip:#4a5568;--b-tip:#f1f2f4;
--n-fill:#ffffff;--n-stroke:#8a8f98;--n-db:#e8f0fc;--n-cache:#fdf1e4;--n-queue:#efe8fb;--n-client:#eaf5ef;--n-blob:#f3efe6;--n-ext:#f2f2f2;--e:#5b616b;"""
DARK = """--bg:#15171b;--bg2:#1c1f24;--card:#1f2228;--fg:#e6e7ea;--fg2:#c2c6cd;--mut:#949aa4;--line:#343943;
--acc:#7fb0ff;--acc2:#5fd0bd;--code:#262a31;
--c-video:#7fb0ff;--b-video:#1b2433;--c-add:#5fd0bd;--b-add:#16292a;--c-fix:#ff8a7a;--b-fix:#33201e;
--c-interview:#c4a3ff;--b-interview:#261f36;--c-warn:#f0bd62;--b-warn:#30281a;--c-tip:#aeb6c2;--b-tip:#23262c;
--n-fill:#23272e;--n-stroke:#7d8592;--n-db:#1d2a3f;--n-cache:#3a2b1b;--n-queue:#2a2140;--n-client:#1b3226;--n-blob:#2f2a20;--n-ext:#2a2a2a;--e:#a6adb8;"""

CSS = f""":root{{{LIGHT}color-scheme:light}}
@media (prefers-color-scheme:dark){{:root{{{DARK}color-scheme:dark}}:root:has(#theme-toggle:checked){{{LIGHT}color-scheme:light}}}}
@media (prefers-color-scheme:light){{:root:has(#theme-toggle:checked){{{DARK}color-scheme:dark}}}}
*{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:12px}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16.5px/1.75 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei","Segoe UI",Roboto,sans-serif;
padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}}
.sr{{position:absolute;opacity:0;pointer-events:none;width:1px;height:1px}}
.app{{max-width:1180px;margin:0 auto;padding:0 16px 40px;position:relative}}
.theme-btn{{position:absolute;top:14px;right:16px;width:36px;height:36px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;cursor:pointer;background:var(--card);color:var(--fg2);font-size:18px;user-select:none}}
#theme-toggle:focus-visible ~ .app .theme-btn{{outline:2px solid var(--acc)}}
a{{color:var(--acc);text-decoration:none}} a:hover{{text-decoration:underline}}
.hero{{padding:22px 0 18px;border-bottom:1px solid var(--line);margin-bottom:18px}}
.crumbs{{font-size:14px;color:var(--mut);padding-right:48px}} .crumbs span{{margin:0 4px}}
.ep-badge{{display:flex;gap:8px;align-items:center;margin-top:10px;font-weight:700;color:var(--acc2);letter-spacing:.04em;font-size:14px}}
.type{{font-weight:600;font-size:12px;padding:1px 8px;border-radius:99px;border:1px solid currentColor;letter-spacing:0}}
.type-concept{{color:var(--c-video)}} .type-design{{color:var(--c-interview)}} .type-pattern{{color:var(--c-add)}}
h1{{font-size:clamp(26px,6vw,36px);line-height:1.2;margin:6px 0 2px;letter-spacing:-.01em}}
.zh-title{{margin:0;color:var(--fg2);font-size:18px}}
.meta{{display:flex;flex-wrap:wrap;gap:6px 18px;margin:12px 0 0;font-size:14px}}
.meta div{{display:flex;gap:6px}} .meta dt{{color:var(--mut)}} .meta dd{{margin:0}}
.lede{{margin:12px 0 0;padding:10px 14px;background:var(--bg2);border-radius:8px;color:var(--fg2);font-size:15px}}
.layout{{display:block}}
.toc-side{{display:none}}
.toc-mobile{{border:1px solid var(--line);border-radius:10px;background:var(--card);margin-bottom:18px;font-size:15px}}
.toc-mobile summary{{padding:10px 14px;cursor:pointer;font-weight:600}}
.toc-mobile ol,.toc-side ol{{margin:0;padding:0 14px 10px 34px}} .toc-mobile ol ol,.toc-side ol ol{{padding:2px 0 2px 18px;font-size:.93em}}
.toc-mobile li,.toc-side li{{margin:2px 0}}
@media (min-width:1000px){{
 .layout{{display:grid;grid-template-columns:250px minmax(0,1fr);gap:36px}}
 .toc-side{{display:block;position:sticky;top:12px;align-self:start;max-height:calc(100vh - 24px);overflow:auto;font-size:14px;line-height:1.5;padding-right:6px}}
 .toc-side ol{{padding:0 0 0 26px}} .toc-h{{font-weight:700;color:var(--mut);margin:0 0 6px}}
 .toc-mobile{{display:none}}
}}
.content{{min-width:0;max-width:820px}}
.content h2{{font-size:24px;margin:40px 0 10px;padding-top:6px;border-top:2px solid var(--line)}}
.content h3{{font-size:19px;margin:28px 0 8px}}
.content h4{{font-size:17px;margin:20px 0 6px;color:var(--fg2)}}
.content p,.content li{{overflow-wrap:anywhere}}
.content ul,.content ol{{padding-left:1.4em}}
code{{font:0.9em/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--code);padding:1px 5px;border-radius:4px}}
pre{{background:var(--code);padding:12px 14px;border-radius:8px;overflow-x:auto;font-size:14px;line-height:1.55}} pre code{{background:none;padding:0}}
.tw{{overflow-x:auto;margin:12px 0;border:1px solid var(--line);border-radius:8px;-webkit-overflow-scrolling:touch}}
table{{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.55}}
th,td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;min-width:90px}}
th{{background:var(--bg2);font-weight:650}} tr:last-child td{{border-bottom:none}}
blockquote{{margin:12px 0;padding:4px 14px;border-left:3px solid var(--line);color:var(--fg2)}}
.ts{{display:inline-block;font-size:12.5px;font-weight:600;line-height:1.4;padding:0 7px;border-radius:99px;background:var(--b-video);color:var(--c-video);white-space:nowrap;vertical-align:1px;margin:0 2px}}
.xref{{font-weight:600}}
.admonition{{margin:16px 0;padding:10px 14px 4px;border-radius:8px;border-left:4px solid var(--c-tip);background:var(--b-tip)}}
.admonition>p.admonition-title{{margin:0 0 4px;font-weight:700;font-size:15px}}
.admonition>p.admonition-title::before{{content:var(--ic,'');margin-right:6px}}
.admonition.video{{border-color:var(--c-video);background:var(--b-video)}} .admonition.video>.admonition-title{{color:var(--c-video)}} .admonition.video{{--ic:'🎬'}}
.admonition.add{{border-color:var(--c-add);background:var(--b-add)}} .admonition.add>.admonition-title{{color:var(--c-add)}} .admonition.add{{--ic:'➕'}}
.admonition.fix{{border-color:var(--c-fix);background:var(--b-fix)}} .admonition.fix>.admonition-title{{color:var(--c-fix)}} .admonition.fix{{--ic:'⚠️'}}
.admonition.interview{{border-color:var(--c-interview);background:var(--b-interview)}} .admonition.interview>.admonition-title{{color:var(--c-interview)}} .admonition.interview{{--ic:'🎯'}}
.admonition.warn{{border-color:var(--c-warn);background:var(--b-warn)}} .admonition.warn>.admonition-title{{color:var(--c-warn)}} .admonition.warn{{--ic:'🚧'}}
.admonition.summary{{border-color:var(--acc2);background:var(--bg2)}} .admonition.summary>.admonition-title{{color:var(--acc2)}} .admonition.summary{{--ic:'📌'}}
.admonition.tip{{--ic:'💡'}}
.legend{{font-size:13px;color:var(--mut);display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 8px}}
.lg{{padding:0 8px;border-radius:4px;border-left:3px solid}} .lg-video{{border-color:var(--c-video);background:var(--b-video)}}
.lg-add{{border-color:var(--c-add);background:var(--b-add)}} .lg-fix{{border-color:var(--c-fix);background:var(--b-fix)}}
.lg-interview{{border-color:var(--c-interview);background:var(--b-interview)}} .lg-warn{{border-color:var(--c-warn);background:var(--b-warn)}}
.lg-note{{flex-basis:100%}}
figure.dg{{margin:18px 0;padding:10px 6px 6px;border:1px solid var(--line);border-radius:10px;background:var(--card)}}
figure.dg .dgs{{overflow-x:auto;-webkit-overflow-scrolling:touch}} figure.dg svg{{width:100%;height:auto;display:block;margin:0 auto}}
figure.dg .dg-hint{{display:none;font-size:12px;opacity:.8}} @media (max-width:600px){{figure.dg .dg-hint{{display:block}}}}
figure.dg figcaption{{text-align:center;font-size:13px;color:var(--mut);margin-top:4px}}
.dg .n{{fill:var(--n-fill);stroke:var(--n-stroke);stroke-width:1.3}}
.dg .n-db{{fill:var(--n-db)}} .dg .n-cache{{fill:var(--n-cache)}} .dg .n-queue{{fill:var(--n-queue)}} .dg .n-client{{fill:var(--n-client)}}
.dg .n-blob{{fill:var(--n-blob)}} .dg .n-ext{{fill:var(--n-ext);stroke-dasharray:5 3}} .dg .n-note{{fill:var(--b-warn);stroke:var(--c-warn)}}
.dg .n-gw,.dg .n-lb{{fill:var(--b-video)}} .dg .n-worker{{fill:var(--b-add)}}
.dg .n-line{{stroke:var(--n-stroke);stroke-width:1.1;fill:none}}
.dg .t{{fill:var(--fg);font-size:14px;font-weight:600;text-anchor:middle;font-family:inherit}}
.dg .tsub{{fill:var(--mut);font-size:12px;text-anchor:middle;font-family:inherit}}
.dg .tl{{fill:var(--fg2);font-size:12px;text-anchor:middle;font-family:inherit}} .dg .tlft{{text-anchor:start}}
.dg .tn{{fill:var(--fg);font-size:12px;font-family:inherit}}
.dg .lb{{fill:var(--card);opacity:.92}}
.dg .e{{stroke:var(--e);stroke-width:1.4;fill:none}} .dg .dash{{stroke-dasharray:5 4}}
.dg .ahp{{fill:var(--e)}} .dg .life{{stroke:var(--line);stroke-width:1.2;stroke-dasharray:3 4}}
.foot{{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:14px;color:var(--mut)}}
.pn{{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:10px}}
.cards{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.card h3{{margin:6px 0 2px;font-size:17px;line-height:1.35}} .card .zh{{margin:0;color:var(--fg2);font-size:14px}}
.card .summ{{margin:6px 0 0;color:var(--mut);font-size:13.5px;line-height:1.55}}
.card-top{{display:flex;gap:8px;align-items:center;font-size:12.5px;color:var(--mut);flex-wrap:wrap}}
.ep-no{{font-weight:700;color:var(--acc2)}} .pending{{color:var(--c-warn);font-weight:600}} .is-pending{{opacity:.6}}
hr{{border:none;border-top:1px solid var(--line);margin:28px 0}}
dl.terms dt{{font-weight:650}}
@media print{{.toc-side,.toc-mobile,.theme-btn{{display:none}} body{{background:#fff}}}}
"""
