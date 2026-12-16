# Сборка сайта отдела трафика: src/*.md → docs/*.html (для GitHub Pages).
# Запуск: python build.py   (нужен пакет markdown: pip install markdown)
# Гайд TNL берётся из онлайн-документа: выгрузить его в markdown и положить в src/tnl.md.
import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "docs"
PAGES = [("index", "Главная"), ("tnl", "TNL"), ("mir", "MIR"), ("rad", "RAD"), ("al", "AL"), ("table", "Таблица"), ("templates", "Шаблоны")]
PLACEHOLDER = re.compile(r"(\{[^{}\n]+\}|\b(?:ИМЯ|НИША|ТЕМА|NAME|NICHE)\b)")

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
        body = re.sub(r"<table>", '<div class="table"><table>', body).replace("</table>", "</table></div>")
        body = templates_html(body)
        body = body.replace("<p>{{ROUTING}}</p>", routing)
        if name != "index":
            body = collapse(body, "h2", "sec", inner=lambda c: collapse(c, "h3", "sub"))
            tools = '<div class="tools"><button type="button" data-open="1">Развернуть всё</button><button type="button" data-open="0">Свернуть всё</button></div>'
            body = re.sub(r"(<details class=\"sec\")", tools + r"\1", body, count=1)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body)
        page_title = re.sub("<[^>]+>", "", h1.group(1)) if h1 else title
        toc = conv.toc if name != "index" else ""
        nav = "".join(f'<a href="{p}.html"{" class=\"active\"" if p == name else ""}>{t}</a>' for p, t in PAGES[1:])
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
