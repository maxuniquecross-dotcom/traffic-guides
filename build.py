# Сборка сайта отдела трафика: src/*.md → docs/*.html (для GitHub Pages).
# Запуск: python build.py   (нужен пакет markdown: pip install markdown)
# Источник правды — src/*.md. В гайде с {{MAP}} карта строится из заголовков «## Шаг N. …» и их «###».
import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "docs"
PAGES = [("index", "Главная"), ("onboarding", "Онбординг"), ("tnl", "TNL"), ("mir", "MIR"), ("rad", "RAD"), ("al", "AL"), ("table", "Таблица"), ("templates", "Шаблоны")]
NAV_HIDDEN = {"templates"}  # страница-заглушка для старых ссылок, в меню не показываем
PLACEHOLDER = re.compile(r"(\{[^{}\n]+\}|\b(?:ФАКТ ПРО БЛОГ|ИМЯ|НИША|ТЕМА|ВРЕМЯ|ДЕНЬ|NAME|NICHE|TIME|DAY)\b)")

CSS = """
:root{--bg:#fbfaf7;--panel:#fff;--text:#1d1d1b;--muted:#6b6a64;--line:#e6e3dc;--accent:#2e5e4e;--accent-soft:#e4efe9;--mark:#fff1c2;--code:#f4f2ec}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#151614;--panel:#1d1f1c;--text:#ecebe6;--muted:#a3a29b;--line:#30332e;--accent:#8fc7af;--accent-soft:#22302a;--mark:#4a3f14;--code:#232622}}
:root[data-theme="dark"]{--bg:#151614;--panel:#1d1f1c;--text:#ecebe6;--muted:#a3a29b;--line:#30332e;--accent:#8fc7af;--accent-soft:#22302a;--mark:#4a3f14;--code:#232622}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
header{position:sticky;top:0;z-index:10;background:var(--panel);border-bottom:1px solid var(--line)}
header nav{max-width:1180px;margin:0 auto;padding:10px 16px;display:flex;gap:6px;flex-wrap:wrap;align-items:center}
header .brand{font-weight:700;margin-right:10px}
header a{color:var(--text);text-decoration:none;padding:6px 12px;border-radius:8px}
header a:hover{background:var(--accent-soft)}
header a.active{background:var(--accent);color:var(--panel)}
.wrap{max-width:1180px;margin:0 auto;padding:24px 16px 80px;display:grid;grid-template-columns:240px minmax(0,1fr);gap:40px}
.wrap.single{grid-template-columns:minmax(0,1fr);max-width:900px}
aside{position:sticky;top:70px;align-self:start;max-height:calc(100vh - 90px);overflow:auto;font-size:14px}
aside .toc-title{font-weight:600;color:var(--muted);text-transform:uppercase;font-size:12px;letter-spacing:.05em;margin-bottom:8px}
aside ul{list-style:none;margin:0;padding:0}
aside li{margin:2px 0}
aside li li{padding-left:12px}
aside a{color:var(--muted);text-decoration:none;display:block;padding:3px 8px;border-radius:6px}
aside a:hover{color:var(--text);background:var(--accent-soft)}
main{min-width:0}
h1{font-size:30px;line-height:1.25;margin:0 0 16px}
h2{font-size:23px;margin:40px 0 12px;padding-top:12px;border-top:1px solid var(--line)}
h3{font-size:18px;margin:28px 0 10px}
a{color:var(--accent)}
p,li{max-width:76ch}
.table{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:10px;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line)}
th{background:var(--code);font-weight:600}
tr:last-child td{border-bottom:none}
code{background:var(--code);padding:1px 5px;border-radius:4px}
.tpl{position:relative;margin:12px 0 22px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.tpl pre{margin:0;padding:16px 16px 18px;white-space:pre-wrap;word-wrap:break-word;font:15px/1.55 inherit;font-family:inherit}
.tpl button{position:absolute;top:8px;right:8px;border:1px solid var(--line);background:var(--bg);color:var(--text);border-radius:8px;padding:5px 10px;font:13px inherit;font-family:inherit;cursor:pointer}
.tpl button:hover{background:var(--accent-soft)}
.tpl pre{padding-right:110px}
mark{background:var(--mark);color:inherit;border-radius:3px;padding:0 2px}
.updated{color:var(--muted);font-size:14px;margin:-8px 0 20px}
.route{background:var(--accent-soft);border:1px solid var(--line);border-radius:12px;padding:6px 16px 4px;margin:18px 0 26px}
.route .table{background:var(--panel)}
.tools{display:flex;gap:8px;margin:6px 0 14px}
.tools button{border:1px solid var(--line);background:var(--panel);color:var(--text);border-radius:8px;padding:6px 12px;font:14px inherit;font-family:inherit;cursor:pointer}
.tools button:hover{background:var(--accent-soft)}
details{scroll-margin-top:72px}
details.sec{border:1px solid var(--line);border-radius:12px;background:var(--panel);margin:10px 0}
details.sec>summary{list-style:none;cursor:pointer;padding:12px 16px;display:flex;align-items:center;gap:10px}
details.sec>summary::-webkit-details-marker,details.sub>summary::-webkit-details-marker{display:none}
details.sec>summary h2{margin:0;padding:0;border:0;font-size:20px}
details.sec>summary::before,details.sub>summary::before{content:"▸";color:var(--accent);font-size:16px;transition:transform .15s;flex:none}
details[open]>summary::before{transform:rotate(90deg)}
details.sec>.body{padding:0 18px 14px}
details.sub{border-top:1px solid var(--line);margin:0}
details.sub:first-child{border-top:0}
details.sub>summary{list-style:none;cursor:pointer;padding:10px 4px;display:flex;align-items:center;gap:10px}
details.sub>summary h3{margin:0;font-size:17px}
details.sub>.body{padding:0 4px 10px 26px}
details.sec>.body>details.sub:first-child{margin-top:4px}
.mm{position:relative;margin:18px 0 26px;padding:16px 16px 6px;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.mm-root{display:inline-block;background:var(--accent);color:var(--panel);font-weight:700;border-radius:10px;padding:8px 14px;margin-bottom:6px}
.mm-hint{color:var(--muted);font-size:14px;margin:0 0 8px}
.mm ol{list-style:none;margin:0;padding:0 0 0 18px;border-left:2px solid var(--accent-soft);margin-left:16px}
.mm li.step{position:relative;display:grid;grid-template-columns:minmax(190px,260px) minmax(0,1fr);gap:6px 14px;align-items:start;padding:8px 0 8px 22px;max-width:none}
.mm li.step::before{content:"";position:absolute;left:-18px;top:22px;width:28px;border-top:2px solid var(--accent-soft)}
.mm .num{position:absolute;left:-33px;top:9px;width:28px;height:28px;border-radius:50%;background:var(--accent);color:var(--panel);font-weight:700;font-size:14px;display:flex;align-items:center;justify-content:center}
.mm a.st{font-weight:600;color:var(--text);text-decoration:none;padding:3px 0;line-height:1.35}
.mm a.st:hover{color:var(--accent)}
.mm .leaves{display:flex;flex-wrap:wrap;gap:6px}
.mm .leaves a{font-size:13.5px;line-height:1.3;text-decoration:none;color:var(--text);background:var(--accent-soft);border:1px solid var(--line);border-radius:999px;padding:4px 10px}
.mm .leaves a:hover{border-color:var(--accent)}
.stepnum{color:var(--muted);font-size:13px;font-weight:600;margin-left:auto;white-space:nowrap}
a.next{display:inline-block;margin:14px 0 4px;padding:8px 14px;border-radius:10px;background:var(--accent);color:var(--panel);text-decoration:none;font-weight:600}
a.next:hover{opacity:.9}
@media (max-width:640px){.mm li.step{grid-template-columns:minmax(0,1fr)}.mm{padding:14px 10px 4px}}
.mmap{margin:14px 0 22px;padding:16px 14px 14px;background:var(--panel);border:1px solid var(--line);border-radius:14px}
.mmap-root{display:table;margin:0 auto;background:var(--accent);color:var(--panel);font-weight:700;border-radius:12px;padding:8px 18px;font-size:17px}
.mmap-trunk{width:2px;height:16px;background:var(--line);margin:0 auto}
.mmap-branches{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;border-top:2px solid var(--line);padding-top:14px}
.br{--h:150;position:relative;border:1px solid var(--line);border-top:4px solid hsl(var(--h) 45% 45%);border-radius:12px;padding:10px 12px 8px;background:hsl(var(--h) 40% 50% / .06)}
.br::before{content:"";position:absolute;top:-20px;left:50%;width:2px;height:14px;background:var(--line)}
.br:nth-child(5n+2){--h:212}.br:nth-child(5n+3){--h:28}.br:nth-child(5n+4){--h:280}.br:nth-child(5n+5){--h:350}
.br-h{font-weight:700;font-size:16px;margin-bottom:6px;color:hsl(var(--h) 45% 40%)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .br-h{color:hsl(var(--h) 50% 68%)}}
.n2{margin:8px 0 4px}
.n2-h{display:inline-block;font-size:12.5px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin-bottom:2px}
.n2 ul{list-style:none;margin:0;padding:0 0 0 10px;border-left:2px solid hsl(var(--h) 40% 50% / .35)}
.n2 li{position:relative;margin:3px 0;padding-left:10px;font-size:15px;line-height:1.45;max-width:none}
.n2 li::before{content:"";position:absolute;left:-10px;top:.72em;width:12px;border-top:2px solid hsl(var(--h) 40% 50% / .35)}
.n2 li.redir{color:var(--muted);font-style:italic}
.n2 li.warn{font-weight:600;color:hsl(0 60% 45%)}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .n2 li.warn{color:hsl(0 70% 72%)}}
.n2.leaf{font-size:15px}
.chips{display:flex;flex-wrap:wrap;gap:5px;padding:2px 0}
.chips button{font:13.5px/1.3 inherit;font-family:inherit;color:var(--text);background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:3px 9px;cursor:pointer}
.chips button:hover{border-color:hsl(var(--h) 45% 45%)}
.chips button.ok{background:var(--accent-soft)}
.n2 li.chipline{padding-left:0}.n2 li.chipline::before{display:none}
.sheet{overflow-x:auto;margin:14px 0 6px;border:1px solid var(--line);border-radius:8px}
table.sh{border-collapse:collapse;font-size:13px;min-width:100%;background:#fff;color:#202124}
table.sh th{background:#E8DFF0;font-weight:600;text-align:left;padding:6px 8px;border:1px solid #c9c9c9;white-space:nowrap;vertical-align:bottom;line-height:1.3}
table.sh td{padding:7px 8px;border:1px solid #d9d9d9;white-space:nowrap;position:relative}
table.sh .rn{background:#f1f3f4;color:#5f6368;text-align:center;width:34px;font-weight:400}
table.sh td.c-green{background:#d9ead3}table.sh td.c-yel{background:#fff2cc}table.sh td.c-grey{background:#d9d9d9}
table.sh td.c-redfill{background:#f4cccc}table.sh td.c-red{background:#ea9999}table.sh td.c-blue{background:#cfe2f3}
table.sh td.c-g{background:#93c47d}table.sh td.c-r{background:#e06666}
table.sh tr.blue td{border-bottom:3px solid #1155cc}
table.sh td.hl{outline:2px solid #d93025;outline-offset:-2px}
.pin{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:50%;background:#d93025;color:#fff;font:700 11px/1 system-ui,sans-serif;margin-right:6px;vertical-align:1px}
ol.pins{list-style:none;counter-reset:p;padding-left:0;margin:8px 0 18px}
ol.pins li{counter-increment:p;position:relative;padding-left:28px;margin:6px 0}
ol.pins li::before{content:counter(p);position:absolute;left:0;top:.15em;width:18px;height:18px;border-radius:50%;background:#d93025;color:#fff;font:700 11px/18px system-ui,sans-serif;text-align:center}
img.shot{display:block;max-width:100%;height:auto;border:1px solid var(--line);border-radius:8px;margin:8px 0 18px}
img.shot.narrow{max-width:min(360px,100%)}
@media (max-width:860px){.wrap{grid-template-columns:minmax(0,1fr);gap:0}aside{display:none}h1{font-size:25px}.tpl pre{padding-right:16px;padding-top:44px}}
"""

JS = """
document.querySelectorAll('.tpl button').forEach(function(b){b.addEventListener('click',function(){
  var t=b.parentNode.querySelector('pre').innerText;
  var done=function(){b.textContent='Скопировано';setTimeout(function(){b.textContent='Скопировать'},1500)};
  if(navigator.clipboard){navigator.clipboard.writeText(t).then(done,function(){fallback(t);done()})}else{fallback(t);done()}
})});
function openTo(id){var el=document.getElementById(id);if(!el)return;var n=el;while(n){if(n.tagName==='DETAILS')n.open=true;n=n.parentElement}el.scrollIntoView({block:'start'})}
window.addEventListener('hashchange',function(){openTo(decodeURIComponent(location.hash.slice(1)))});
if(location.hash)openTo(decodeURIComponent(location.hash.slice(1)));
document.querySelectorAll('aside a, main a[href^="#"]').forEach(function(a){a.addEventListener('click',function(){var h=a.getAttribute('href');if(h&&h[0]==='#'){setTimeout(function(){openTo(decodeURIComponent(h.slice(1)))},0)}})});
document.querySelectorAll('.tools button').forEach(function(b){b.addEventListener('click',function(){var o=b.getAttribute('data-open')==='1';document.querySelectorAll('main details').forEach(function(d){d.open=o})})});
document.querySelectorAll('.chips button').forEach(function(b){b.addEventListener('click',function(){var t=b.textContent;var done=function(){b.classList.add('ok');setTimeout(function(){b.classList.remove('ok')},1200)};if(navigator.clipboard){navigator.clipboard.writeText(t).then(done,function(){fallback(t);done()})}else{fallback(t);done()}})});
function fallback(t){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(e){}document.body.removeChild(a)}
"""


def clean_tnl(md: str) -> str:
    lines = md.split("\n")
    out = []
    for i, line in enumerate(lines):
        if i < 5 and re.match(r"^[A-Z][a-z]{2} \d{1,2}, \d{4} · ", line):
            out.append('<p class="updated">Онлайн-версия гайда TNL, обновлено 06.12.2026</p>')
            continue
        if line.startswith("&#91;image:"):
            continue
        out.append(line)
    md = "\n".join(out).replace("&#32;", "")
    return md.replace("# Как искать блогеров для запусков", "# TNL: как искать блогеров для запусков", 1)


STEP = re.compile(r"^Шаг (\d+)\.\s*(.*)$")


def mind_map(tokens, root: str) -> str:
    """Карта гайда: шаги (h2 «Шаг N. …») и их подразделы (h3) ссылками на разделы страницы."""
    rows = []
    for t in tokens:
        m = STEP.match(html.unescape(t["name"]))
        if not m:
            continue
        leaves = "".join(f'<a href="#{c["id"]}">{c["name"]}</a>' for c in t.get("children", []))
        rows.append(f'<li class="step"><span class="num">{m.group(1)}</span><a class="st" href="#{t["id"]}">{html.escape(m.group(2))}</a>'
                    f'<div class="leaves">{leaves}</div></li>')
    return (f'<div class="mm"><div class="mm-root">{html.escape(root)}</div>'
            f'<p class="mm-hint">Карта гайда: шаги по порядку. Нажми на шаг или пункт — откроется нужный раздел.</p>'
            f'<ol>{"".join(rows)}</ol></div>')


def step_nav(body: str, tokens) -> str:
    """Внизу каждого шага — кнопка «Дальше: следующий шаг», в заголовке — «шаг N из M»."""
    steps = [t for t in tokens if STEP.match(html.unescape(t["name"]))]
    for i, t in enumerate(steps):
        head = f'<details class="sec" id="{t["id"]}"><summary><h2>'
        start = body.find(head)
        if start < 0:
            continue
        end_sum = body.find("</h2>", start)
        body = body[:end_sum + 5] + f'<span class="stepnum">{i + 1} из {len(steps)}</span>' + body[end_sum + 5:]
        if i + 1 < len(steps):
            nxt = steps[i + 1]
            # конец этого блока: начало следующего шага
            nstart = body.find(f'<details class="sec" id="{nxt["id"]}">')
            close = body.rfind("</div></details>", start, nstart)
            body = body[:close] + f'<a class="next" href="#{nxt["id"]}">Дальше: {nxt["name"]} →</a>' + body[close:]
    return body


def _inline(t: str) -> str:
    out = markdown.markdown(re.sub(r"^(\d+)\. ", r"\1\\. ", t.strip()))
    return re.sub(r"^<p>|</p>$", "", out)


def mindmap_html(body: str) -> str:
    """```mindmap: первая строка — корень, «- » с отступом в 2 пробела — уровни. «~» — запросы-кнопки, «→» — куда уходит лид."""
    def render(m):
        lines = [l for l in html.unescape(m.group(1)).split("\n") if l.strip()]
        root, tree = lines[0].strip(), []
        for l in lines[1:]:
            lvl = (len(l) - len(l.lstrip(" "))) // 2
            node = {"t": l.strip()[2:], "c": []}
            if lvl == 0:
                tree.append(node)
            elif lvl == 1:
                tree[-1]["c"].append(node)
            else:
                tree[-1]["c"][-1]["c"].append(node)
        def leaf(t):
            if t.startswith("~"):
                chips = "".join(f'<button type="button">{html.escape(x.strip())}</button>' for x in t[1:].split(",") if x.strip())
                return f'<li class="chipline"><div class="chips">{chips}</div></li>'
            if t.startswith("!"):
                return f'<li class="warn">{_inline(t[1:])}</li>'
            cls = ' class="redir"' if t.startswith("→") else ""
            return f"<li{cls}>{_inline(t)}</li>"
        brs = []
        for b in tree:
            inner = []
            for n in b["c"]:
                if n["c"]:
                    inner.append(f'<div class="n2"><div class="n2-h">{_inline(n["t"])}</div><ul>{"".join(leaf(x["t"]) for x in n["c"])}</ul></div>')
                else:
                    inner.append(f'<div class="n2"><ul>{leaf(n["t"])}</ul></div>')
            brs.append(f'<section class="br"><div class="br-h">{_inline(b["t"])}</div>{"".join(inner)}</section>')
        return (f'<div class="mmap"><div class="mmap-root">{html.escape(root)}</div><div class="mmap-trunk"></div>'
                f'<div class="mmap-branches">{"".join(brs)}</div></div>')
    return re.sub(r'<pre><code class="language-mindmap">(.*?)</code></pre>', render, body, flags=re.S)


def templates_html(body: str) -> str:
    def repl(m):
        text = html.unescape(m.group(1))
        marked = PLACEHOLDER.sub(lambda x: f"<mark>{x.group(1)}</mark>", html.escape(text.rstrip("\n")))
        return f'<div class="tpl"><button type="button">Скопировать</button><pre>{marked}</pre></div>'
    return re.sub(r'<pre><code class="language-template">(.*?)</code></pre>', repl, body, flags=re.S)


def collapse(body: str, tag: str, cls: str, inner=None) -> str:
    """Каждый заголовок tag с текстом до следующего такого же — в сворачиваемый блок <details>."""
    parts = re.split(rf'(<{tag} id="[^"]*">.*?</{tag}>)', body, flags=re.S)
    out = [parts[0]]
    for i in range(1, len(parts), 2):
        m = re.match(rf'<{tag} id="([^"]*)">(.*?)</{tag}>', parts[i], flags=re.S)
        content = parts[i + 1] if i + 1 < len(parts) else ""
        if inner:
            content = inner(content)
        out.append(f'<details class="{cls}" id="{m.group(1)}"><summary><{tag}>{m.group(2)}</{tag}></summary>'
                   f'<div class="body">{content}</div></details>')
    return "".join(out)


def build() -> None:
    routing_md = (SRC / "_routing.md").read_text(encoding="utf-8")
    routing = markdown.markdown(routing_md, extensions=["tables"])
    routing = re.sub(r"<table>", '<div class="table"><table>', routing).replace("</table>", "</table></div>")
    routing = f'<div class="route">{routing}</div>'
    OUT.mkdir(exist_ok=True)
    for name, title in PAGES:
        md_text = (SRC / f"{name}.md").read_text(encoding="utf-8")
        if name == "tnl":
            md_text = clean_tnl(md_text)
        conv = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                                 extension_configs={"toc": {"toc_depth": "2-3", "slugify": lambda v, s: re.sub(r"[^\w-]+", "-", v.lower()).strip("-")}})
        body = conv.convert(md_text)
        body = re.sub(r"<table>(.*?)</table>", r'<div class="table"><table>\1</table></div>', body, flags=re.S)
        body = templates_html(body)
        body = mindmap_html(body)
        body = body.replace("<p>{{ROUTING}}</p>", routing)
        if "<p>{{MAP}}</p>" in body:
            body = body.replace("<p>{{MAP}}</p>", mind_map(conv.toc_tokens, title + ": путь одного лида"))
        if name != "index":
            body = collapse(body, "h2", "sec", inner=lambda c: collapse(c, "h3", "sub"))
            body = step_nav(body, conv.toc_tokens)
            tools = '<div class="tools"><button type="button" data-open="1">Развернуть всё</button><button type="button" data-open="0">Свернуть всё</button></div>'
            body = re.sub(r"(<details class=\"sec\")", tools + r"\1", body, count=1)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body)
        page_title = re.sub("<[^>]+>", "", h1.group(1)) if h1 else title
        toc = conv.toc if name != "index" else ""
        nav = "".join(f'<a href="{p}.html"{" class=\"active\"" if p == name else ""}>{t}</a>' for p, t in PAGES[1:] if p not in NAV_HIDDEN)
        aside = f'<aside><div class="toc-title">Содержание</div>{toc}</aside>' if toc and "<li>" in toc else ""
        page = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{html.escape(page_title)}</title><style>{CSS}</style></head>
<body><header><nav><a class="brand" href="index.html">Отдел трафика</a>{nav}</nav></header>
<div class="wrap{'' if aside else ' single'}">{aside}<main>{body}</main></div>
<script>{JS}</script></body></html>"""
        (OUT / f"{name}.html").write_text(page, encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print("готово:", ", ".join(f"{p}.html" for p, _ in PAGES))


if __name__ == "__main__":
    build()
