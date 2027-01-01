#!/usr/bin/env python3
"""Build the matching international resource directories (not clinical translations)."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://aldenirfilho.github.io/aldenirmed89/"
ROUTES = {"en": ("en/global/", "en", "English"), "zh": ("zh/", "zh-Hans", "简体中文"), "ar": ("ar/", "ar", "العربية")}
UI = {
    "en": {"nav": "Choose a language", "pt": "Portuguese home", "enhome": "Full English home", "resources": "Resource directory", "sections": "Browse by topic", "find": "Search the directory", "placeholder": "Search a topic or resource", "none": "No matching resources", "language": {"pt-BR": "Portuguese", "en": "English"}, "source": "Source language", "open": "Explore resource", "scope": "Language and educational scope", "skip": "Skip to content"},
    "zh": {"nav": "选择语言", "pt": "葡萄牙语原版首页", "enhome": "完整英语首页", "resources": "资源目录", "sections": "按主题浏览", "find": "搜索资源目录", "placeholder": "搜索主题或资源", "none": "未找到相关资源", "language": {"pt-BR": "葡萄牙语", "en": "英语"}, "source": "原始内容语言", "open": "查看资源", "scope": "语言与教育用途说明", "skip": "跳至主要内容"},
    "ar": {"nav": "اختر اللغة", "pt": "الصفحة الأصلية بالبرتغالية", "enhome": "الصفحة الإنجليزية الكاملة", "resources": "دليل الموارد", "sections": "تصفّح حسب الموضوع", "find": "البحث في الدليل", "placeholder": "ابحث عن موضوع أو مورد", "none": "لا توجد موارد مطابقة", "language": {"pt-BR": "البرتغالية", "en": "الإنجليزية"}, "source": "لغة المحتوى الأصلي", "open": "استكشف المورد", "scope": "اللغة والنطاق التعليمي", "skip": "انتقل إلى المحتوى"},
}
CSS = """
:root { color-scheme:dark; --bg:#071422;--panel:#10273e;--edge:#37536b;--text:#f3f8ff;--muted:#bdcfe1;--accent:#55daff;--gold:#ffd166; }
*{box-sizing:border-box}
body{margin:0;color:var(--text);background:radial-gradient(ellipse at 15% 0%,#173b55 0%,transparent 48rem),var(--bg);font-family:system-ui,-apple-system,"Segoe UI","Noto Sans","Noto Sans Arabic","PingFang SC","Microsoft YaHei",sans-serif;line-height:1.65}
a{color:var(--accent);text-decoration:none} a:hover{text-decoration:underline} a:focus-visible,input:focus-visible{outline:3px solid var(--gold);outline-offset:4px}
.wrap{width:min(1160px,calc(100% - 2rem));margin-inline:auto}
.skip{position:absolute;inset-inline-start:1rem;inset-block-start:1rem;transform:translateY(-200%);background:#fff;color:#071422;padding:.6rem 1rem;border-radius:.4rem;z-index:9}.skip:focus{transform:none}
header{border-block-end:1px solid var(--edge);background:#071422e8}
.top{display:flex;align-items:center;justify-content:space-between;gap:1.1rem;padding-block:1rem;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:.7rem;color:var(--text);font-weight:750;font-size:1.12rem}
.brand img{width:40px;height:40px;border-radius:10px;}
.languages{display:flex;gap:.5rem;align-items:center;flex-wrap:wrap}
.languages a{padding:.4rem .8rem;border:1px solid var(--edge);border-radius:999px;color:var(--text)}
.languages a[aria-current=page]{border-color:var(--accent);background:#173e51;color:#a7efff;font-weight:700}
.hero{padding-block:3.5rem 2.4rem;display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:2rem;align-items:start}
.eyebrow{color:var(--accent);font-weight:700;letter-spacing:.025em;margin:0 0 .6rem}
h1{font-size:clamp(2rem,4.7vw,3.6rem);line-height:1.18;letter-spacing:-.025em;margin:0 0 1rem;overflow-wrap:anywhere}
.lead{font-size:1.08rem;color:var(--muted);max-width:65ch;margin:0}
.author{color:var(--muted);font-size:.9rem}
.actions{display:flex;flex-wrap:wrap;gap:.7rem;margin-block:1.6rem 0}
.actions a{display:inline-block;border:1px solid var(--edge);padding:.65rem .95rem;border-radius:.6rem;color:var(--text);font-weight:650}
.actions a:first-child{background:var(--accent);color:#071422;border-color:var(--accent)}
.notice{border:1px solid #8a7041;border-inline-start:4px solid var(--gold);background:#302b23;border-radius:12px;padding:1.15rem 1.25rem}
.notice h2{color:var(--gold);font-size:1rem;margin:0 0 .5rem}
.notice p{margin:0;color:#f4e8ce;font-size:.95rem}
.directory{padding-block:1.8rem 3rem;border-block-start:1px solid var(--edge)}
.directory h2{font-size:clamp(1.5rem,3vw,2.2rem);margin:0 0 .7rem}
.topic-nav{display:flex;flex-wrap:wrap;gap:.6rem;margin:1rem 0 1.4rem}
.topic-nav a{padding:.45rem .75rem;border:1px solid var(--edge);border-radius:8px;background:#10273e;color:var(--text);font-size:.89rem}
.finder{max-width:33rem;margin-block:1.1rem 1.7rem}
.finder label{display:block;font-weight:650;margin-block-end:.5rem}
.finder input{background:#071422;color:var(--text);border:1px solid var(--edge);border-radius:9px;width:100%;padding:.8rem 1rem;font:inherit}
.finder input::placeholder{color:#a2b9cd}.finder output{display:block;margin-block-start:.4rem;color:var(--muted)}
.group{margin-block:2.5rem;scroll-margin-block-start:1rem}
.group h3{font-size:1.5rem;margin:0 0 .35rem}.group>p{color:var(--muted);margin:0 0 1.15rem}
.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
.card{display:flex;flex-direction:column;gap:.45rem;background:linear-gradient(140deg,#142e46,#0d2034);border:1px solid var(--edge);border-radius:12px;padding:1rem;min-width:0;min-height:10.4rem}
.card:hover{border-color:var(--accent)}.card h4{font-size:1.09rem;line-height:1.4;margin:0;color:var(--text);overflow-wrap:anywhere}
.card p{color:var(--muted);font-size:.92rem;line-height:1.55;margin:0}
.card .foot{margin-block-start:auto;padding-block-start:.5rem;font-size:.78rem;color:var(--muted);display:flex;justify-content:space-between;align-items:center;gap:.6rem;flex-wrap:wrap}
.card .foot span:last-child{color:var(--accent);font-weight:700}
footer{border-block-start:1px solid var(--edge);padding-block:1.4rem;color:var(--muted);font-size:.9rem}
[hidden]{display:none!important}
@media(max-width:840px){.hero{grid-template-columns:1fr;gap:1.2rem;padding-block:2.4rem 1.8rem}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:540px){.cards{grid-template-columns:1fr}.card{min-height:0}.top{align-items:flex-start;flex-direction:column}}
@media(prefers-color-scheme:light){:root{color-scheme:light;--bg:#f4f8fb;--panel:#fff;--edge:#b4c5d5;--text:#112b42;--muted:#425b70;--accent:#005d75;--gold:#80580f} body{background:radial-gradient(ellipse at 15% 0%,#d9edf5 0%,transparent 48rem),var(--bg)}header,.finder input{background:#fff}.languages a[aria-current=page]{background:#e0f4f9;color:#00546b}.notice{background:#fff8e9;border-color:#c8a35e}.notice p{color:#513d17}.actions a:first-child{background:#005d75;color:#fff}.topic-nav a,.card{background:#fff}.finder input::placeholder{color:#576b7d}}
"""
SCRIPT = """
(function(){
  const q=document.getElementById('directory-search'), out=document.getElementById('directory-status');
  const groups=Array.from(document.querySelectorAll('.group'));
  if(!q||!out)return;
  document.querySelector('.finder').hidden=false;
  function update(){
    const needle=q.value.trim().toLocaleLowerCase();
    let total=0;
    groups.forEach(group=>{
      let n=0;
      const matchGroup=group.querySelector('h3').textContent.toLocaleLowerCase().includes(needle);
      group.querySelectorAll('.card').forEach(card=>{
        const match=matchGroup||card.textContent.toLocaleLowerCase().includes(needle);
        card.hidden=!match;if(match)n++;
      });
      group.hidden=n===0; total+=n;
      const nav=document.querySelector('.topic-nav a[href="#'+group.id+'"]');
      if(nav)nav.hidden=n===0;
    });
    out.textContent=total===0?out.dataset.empty:String(total)+' / '+out.dataset.total;
  }
  q.addEventListener('input',update);update();
})();
"""
def esc(value: str) -> str:
    return html.escape(value, quote=True)

def render(code: str, data: dict) -> str:
    route, lang, label = ROUTES[code]
    u = UI[code]
    back = "../" * route.count("/")
    alt = "\n".join(f'<link rel="alternate" hreflang="{locale}" href="{BASE}{path}">' for path, locale, _ in ROUTES.values())
    language_nav = "".join(
        f'<a href="{back}{path}" lang="{locale}" hreflang="{locale}"' + (' aria-current="page"' if key==code else '') + f'>{esc(name)}</a>'
        for key,(path,locale,name) in ROUTES.items()
    )
    topics = "".join(f'<a href="#topic-{i}">{esc(s["title"])}</a>' for i,s in enumerate(data["sections"],1))
    sections=[]
    for i, section in enumerate(data["sections"],1):
        cards=[]
        for item in section["links"]:
            href, language=item["href"],item["language"]
            assert not href.startswith(("/", "http", "../")) and language in ("pt-BR", "en")
            cards.append(f'''<a class="card" href="{esc(back+href)}" hreflang="{language}">
  <h4>{esc(item["label"])}</h4><p>{esc(item["description"])}</p>
  <div class="foot"><span>{esc(u["source"])}: {esc(u["language"][language])}</span><span>{esc(u["open"])} <span aria-hidden="true">{"←" if data["dir"]=="rtl" else "→"}</span></span></div></a>''')
        sections.append(f'''<section class="group" id="topic-{i}" aria-labelledby="topic-{i}-heading">
<h3 id="topic-{i}-heading">{esc(section["title"])}</h3><p>{esc(section["description"])}</p><div class="cards">{"".join(cards)}</div></section>''')
    total=sum(len(s["links"]) for s in data["sections"])
    og_locale={"en":"en_US","zh":"zh_CN","ar":"ar"}[code]
    return f'''<!doctype html>
<html lang="{lang}" dir="{data["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(data["title"])}</title>
<meta name="description" content="{esc(data["description"])}">
<link rel="canonical" href="{BASE}{route}">
{alt}
<link rel="alternate" hreflang="x-default" href="{BASE}en/global/">
<meta property="og:type" content="website">
<meta property="og:locale" content="{og_locale}">
<meta property="og:title" content="{esc(data["title"])}">
<meta property="og:description" content="{esc(data["description"])}">
<meta property="og:url" content="{BASE}{route}">
<meta property="og:image" content="{BASE}assets/icons/360x-v1/social-card.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{back}assets/icons/360x-v1/icon-64.png" type="image/png">
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">{esc(u["skip"])}</a>
<header><div class="wrap top">
<a class="brand" href="{back}index.html" hreflang="pt-BR"><img src="{back}assets/icons/360x-v1/icon-64.png" alt="" width="40" height="40"><bdi>AldenirMed 360X</bdi></a>
<nav class="languages" aria-label="{esc(u["nav"])}">{language_nav}</nav>
</div></header>
<main id="main" class="wrap">
<section class="hero">
<div><p class="eyebrow">{esc(data["eyebrow"])}</p>
<h1>{esc(data["headline"])}</h1><p class="lead">{esc(data["lead"])}</p><p class="author">{esc(data["author"])}</p>
<div class="actions"><a href="#directory">{esc(u["resources"])}</a><a href="{back}index.html" hreflang="pt-BR">{esc(u["pt"])}</a><a href="{back}en/index.html" hreflang="en">{esc(u["enhome"])}</a></div></div>
<aside class="notice"><h2>{esc(u["scope"])}</h2><p>{esc(data["scope"])}</p></aside>
</section>
<section class="directory" id="directory" aria-labelledby="directory-heading">
<h2 id="directory-heading">{esc(data["choose"])}</h2>
<nav class="topic-nav" aria-label="{esc(u["sections"])}">{topics}</nav>
<div class="finder" hidden><label for="directory-search">{esc(u["find"])}</label>
<input id="directory-search" type="search" autocomplete="off" placeholder="{esc(u["placeholder"])}">
<output id="directory-status" for="directory-search" aria-live="polite" data-empty="{esc(u["none"])}" data-total="{total}"></output></div>
{"".join(sections)}
</section></main>
<footer><div class="wrap">{esc(data["footer"])}</div></footer>
<script>{SCRIPT}</script>
</body>
</html>
'''

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args=parser.parse_args()
    for code,(route,_,_) in ROUTES.items():
        data=json.loads((ROOT/"scripts_admin/international_directory"/f"{code}.json").read_text(encoding="utf-8"))
        target=ROOT/route/"index.html"
        content=render(code,data)
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8")!=content:
                raise SystemExit(f"{target.relative_to(ROOT)}: outdated, regenerate directory.")
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(content,encoding="utf-8")
        print(f"{target.relative_to(ROOT)}: {sum(len(s['links']) for s in data['sections'])} resources")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
