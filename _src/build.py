#!/usr/bin/env python3
"""Builds the Sparrow website (GitHub Pages) from _src/: layout, home, support, blog, sitemap, RSS, llms.txt.

Run: python3 _src/build.py   (from the site/ folder). Output is written next to _src/, ready to commit.
Posts live in _src/posts/<slug>.html with a JSON header in an HTML comment:
<!--meta {"title": ..., "description": ..., "date": "2026-11-29", "part": "cylinder", "faq": [[q, a], ...]} -->
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / '_src'
BASE = 'https://brainyack141.github.io/sparrow'
APP_ID = '6839521492'
APP_URL = f'https://apps.apple.com/gb/app/id{APP_ID}'
BRAND = 'Sparrow'
ORG = 'ThinkingAI Limited'
TODAY = date.today().isoformat()

PARTS = {
    'tap': ('Tap cartridges', 'c_tap'),
    'cylinder': ('Euro cylinder locks', 'c_cylinder'),
    'window': ('uPVC window handles', 'c_window'),
    'handle': ('Door handles', 'c_handle'),
    'seal': ('Shower door seals', 'c_seal'),
    'hinge': ('Window hinges', 'c_hinge'),
    'any': ('Any part', 'c_other'),
}

CSS = """
:root{--sky:#2E78CE;--sky2:#86B3ED;--ink:#14161a;--muted:#5b6170;--card:#f3f5f9;--line:#e6e9f0;--gold:#F1C94B}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:#fff}
a{color:var(--sky)}img{max-width:100%;height:auto}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}.narrow{max-width:740px;margin:0 auto;padding:0 20px}
.top{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.92);backdrop-filter:saturate(1.5) blur(10px);border-bottom:1px solid var(--line)}
.top .wrap{display:flex;align-items:center;gap:18px;height:60px}.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:19px;color:var(--ink);text-decoration:none}
.brand img{width:34px;height:34px;border-radius:9px}.top nav{margin-left:auto;display:flex;gap:18px;font-size:15px}.top nav a{color:var(--ink);text-decoration:none}
.btn{display:inline-flex;align-items:center;gap:10px;background:var(--ink);color:#fff!important;text-decoration:none;font-weight:700;border-radius:999px;padding:13px 22px;font-size:16px}
.btn.small{padding:8px 14px;font-size:14px}.btn .short{display:none}.top .btn.small .short{display:none}.btn.white{background:#fff;color:var(--ink)!important}
.hero{background:linear-gradient(180deg,#2E78CE 0%,#5d98e0 55%,#c9dcf6 100%);color:#fff;overflow:hidden}
.hero .wrap{display:grid;grid-template-columns:1.1fr .9fr;gap:30px;align-items:center;padding-top:56px;padding-bottom:0}
.hero h1{font-size:46px;line-height:1.08;margin:0 0 16px;letter-spacing:-.5px}.hero p.lead{font-size:20px;opacity:.95;margin:0 0 26px}
.hero .shot{align-self:end}.hero .shot img{display:block;width:330px;margin:0 auto;border-radius:36px 36px 0 0;box-shadow:0 -10px 40px rgba(0,0,0,.18)}
.badges{display:flex;gap:12px;flex-wrap:wrap;margin-top:18px;font-size:14px;opacity:.95}.badges span{background:rgba(255,255,255,.18);border-radius:999px;padding:5px 12px}
section{padding:56px 0}h2{font-size:32px;line-height:1.2;margin:0 0 12px;letter-spacing:-.3px}.sub{color:var(--muted);font-size:18px;margin:0 0 28px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.card{background:var(--card);border-radius:22px;padding:22px}.card h3{margin:8px 0 6px;font-size:19px}.card p{margin:0;color:var(--muted);font-size:16px}
.part{display:flex;gap:14px;align-items:center;text-decoration:none;color:var(--ink)}.part img{width:64px;height:64px;border-radius:16px;background:#fff;padding:6px}
.part b{display:block}.part span{color:var(--muted);font-size:15px}
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.steps .card:before{counter-increment:s;content:counter(s);display:inline-grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--sky);color:#fff;font-weight:800}
.faq details{border-bottom:1px solid var(--line);padding:16px 0}.faq summary{font-weight:700;cursor:pointer;font-size:18px}.faq p{margin:10px 0 0;color:#30343c}
.cta{background:linear-gradient(135deg,#2E78CE,#6aa3e6);color:#fff;border-radius:28px;padding:34px;display:flex;gap:24px;align-items:center}
.cta img{width:110px}.cta h2{color:#fff}.cta p{margin:0 0 16px;opacity:.95}
footer{border-top:1px solid var(--line);padding:34px 0;color:var(--muted);font-size:15px}footer .wrap{display:flex;gap:24px;flex-wrap:wrap;justify-content:space-between}footer a{color:var(--muted)}
article h1{font-size:40px;line-height:1.12;margin:30px 0 10px;letter-spacing:-.4px}article .meta{color:var(--muted);font-size:15px;margin-bottom:22px}
article h2{font-size:26px;margin:38px 0 10px}article h3{font-size:20px;margin:26px 0 6px}
.answer{background:#EEF5FF;border-left:5px solid var(--sky);border-radius:14px;padding:16px 18px;margin:0 0 26px;font-size:18px}
.answer b:first-child{display:block;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--sky);margin-bottom:4px}
table{width:100%;border-collapse:collapse;margin:14px 0 22px;font-size:16px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}th{background:var(--card)}
.tip{background:#FFF7DD;border-radius:14px;padding:14px 18px;margin:18px 0}.toc{background:var(--card);border-radius:16px;padding:14px 20px;margin:0 0 26px;font-size:16px}.toc ol{margin:6px 0 0;padding-left:20px}
.appbox{display:flex;gap:16px;align-items:center;background:var(--ink);color:#fff;border-radius:22px;padding:18px 20px;margin:28px 0}.appbox img{width:56px;height:56px;border-radius:14px}.appbox p{margin:0;flex:1}.appbox b{display:block}
.postlist{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}.post{display:block;background:var(--card);border-radius:22px;padding:20px;text-decoration:none;color:var(--ink)}
.post img{width:54px;height:54px}.post h3{margin:8px 0 6px;font-size:19px;line-height:1.3}.post p{margin:0;color:var(--muted);font-size:15px}
.crumbs{font-size:14px;color:var(--muted);margin-top:18px}.crumbs a{color:var(--muted)}
@media(max-width:820px){.top nav{display:none}.top .btn.small{margin-left:auto}.top .btn.small .long{display:none}.top .btn.small .short{display:inline}.appbox{flex-direction:column;text-align:center}.appbox p{flex:none}.hero .wrap{grid-template-columns:1fr;padding-top:36px}.hero h1{font-size:36px}.grid3,.steps,.postlist,.grid2{grid-template-columns:1fr}.top nav a.hide{display:none}.cta{flex-direction:column;text-align:center}article h1{font-size:32px}}
"""


def esc(s):
    return html.escape(s, quote=True)


def app_badge(cls='btn'):
    return (f'<a class="{cls}" href="{APP_URL}" rel="nofollow">'
            '<svg width="18" height="22" viewBox="0 0 17 20" aria-hidden="true"><path fill="currentColor" d="M14.1 10.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9C3.5 4.8 1.9 5.8 1 7.4c-1.9 3.2-.5 8 1.3 10.6.9 1.3 2 2.7 3.4 2.6 1.4-.1 1.9-.9 3.5-.9s2.1.9 3.5.9c1.4 0 2.4-1.3 3.2-2.6 1-1.5 1.4-2.9 1.4-3-.1 0-2.8-1-2.8-4.4M11.6 3c.7-.9 1.2-2 1.1-3.2-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.1 1.1.1 2.3-.6 3-1.5"/></svg>'
            '<span class="long">Download on the App Store</span><span class="short">Get the app</span></a>')


def page(*, path, title, description, body, schema=None, og_image='img/og.png', kind='website', extra_head=''):
    url = f'{BASE}/{path}'
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in (schema or []))
    rel = '../' * path.count('/')
    return f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{url}">
<meta name="apple-itunes-app" content="app-id={APP_ID}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{BRAND}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/{og_image}"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{rel}icon.png"><link rel="apple-touch-icon" href="{rel}icon.png">
<link rel="alternate" type="application/rss+xml" title="Sparrow blog" href="{BASE}/blog/feed.xml">{extra_head}
<style>{CSS}</style>{ld}</head><body>
<header class="top"><div class="wrap"><a class="brand" href="{rel}"><img src="{rel}icon.png" alt="" width="34" height="34">Sparrow</a>
<nav><a href="{rel}blog/">Guides</a><a class="hide" href="{rel}#how">How it works</a><a class="hide" href="{rel}support/">Support</a></nav>{app_badge('btn small')}</div></header>
{body}
<footer><div class="wrap"><div><b>Sparrow</b> by {ORG}<br>Snap a worn household part. Get the exact replacement.</div>
<div><a href="{rel}blog/">Guides</a> · <a href="{rel}support/">Support</a> · <a href="{rel}privacy/">Privacy</a> · <a href="{rel}terms/">Terms</a> · <a href="mailto:support@thinkingai.co.nz">support@thinkingai.co.nz</a></div></div></footer>
</body></html>"""


ORG_LD = {'@context': 'https://schema.org', '@type': 'Organization', 'name': ORG, 'url': BASE + '/', 'logo': BASE + '/icon.png',
          'email': 'support@thinkingai.co.nz'}
APP_LD = {'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': 'Sparrow: Snap & Match Parts', 'operatingSystem': 'iOS',
          'applicationCategory': 'UtilitiesApplication', 'url': BASE + '/', 'installUrl': APP_URL,
          'description': 'Photograph a worn household part next to a £1 coin and Sparrow identifies the exact replacement: tap cartridges, euro cylinder locks, uPVC window and door handles, shower door seals and window hinges.',
          'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'GBP'}, 'publisher': {'@type': 'Organization', 'name': ORG}}


def read_posts():
    posts = []
    for f in sorted((SRC / 'posts').glob('*.html')):
        raw = f.read_text()
        m = re.match(r'<!--meta (.*?)-->\s*', raw, re.S)
        meta = json.loads(m.group(1))
        meta['slug'] = f.stem
        meta['body'] = raw[m.end():]
        posts.append(meta)
    posts.sort(key=lambda p: (p.get('order', 99), p['slug']))
    return posts


def toc(body):
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    if len(heads) < 3:
        return ''
    items = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
    return f'<nav class="toc" aria-label="Contents"><b>In this guide</b><ol>{items}</ol></nav>'


def appbox(part):
    name = PARTS.get(part, PARTS['any'])[0].lower()
    return (f'<div class="appbox"><img src="../../icon.png" alt="Sparrow app icon"><p><b>Not sure which one you have?</b>'
            f'Snap it next to a £1 coin and Sparrow names the exact replacement for {name}, with the measurements to check.</p>{app_badge("btn white small")}</div>')


def build_post(p, posts):
    slug, part = p['slug'], p.get('part', 'any')
    url = f'{BASE}/blog/{slug}/'
    body = p['body'].replace('<!--app-->', appbox(part))
    related = [q for q in posts if q['slug'] != slug and (q.get('part') == part or q.get('part') == 'any')][:2]
    related += [q for q in posts if q['slug'] != slug and q not in related][: 3 - len(related)]
    rel_html = ''.join(f'<a class="post" href="../{q["slug"]}/"><img src="../../img/{PARTS.get(q.get("part","any"), PARTS["any"])[1]}.webp" alt="" width="54" height="54"><h3>{esc(q["title"])}</h3><p>{esc(q["description"])}</p></a>' for q in related)
    faq_html = ''
    ld = [ORG_LD,
          {'@context': 'https://schema.org', '@type': 'Article', 'headline': p['title'], 'description': p['description'], 'datePublished': p['date'],
           'dateModified': p.get('updated', p['date']), 'mainEntityOfPage': url, 'image': f'{BASE}/img/og.png', 'inLanguage': 'en-GB',
           'author': {'@type': 'Organization', 'name': 'Sparrow', 'url': BASE + '/'}, 'publisher': {'@type': 'Organization', 'name': ORG, 'logo': {'@type': 'ImageObject', 'url': BASE + '/icon.png'}}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Sparrow', 'item': BASE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': 'Guides', 'item': BASE + '/blog/'},
              {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url}]}]
    if p.get('faq'):
        faq_html = '<h2 id="faq">Frequently asked questions</h2><div class="faq">' + ''.join(
            f'<details open><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in p['faq']) + '</div>'
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in p['faq']]})
    if p.get('howto'):
        h = p['howto']
        ld.append({'@context': 'https://schema.org', '@type': 'HowTo', 'name': h['name'], 'tool': [{'@type': 'HowToTool', 'name': t} for t in h.get('tools', [])],
                   'step': [{'@type': 'HowToStep', 'position': i + 1, 'text': s} for i, s in enumerate(h['steps'])]})
    pretty = date.fromisoformat(p.get('updated', p['date'])).strftime('%-d %B %Y')
    html_body = f"""<main class="narrow"><div class="crumbs"><a href="../../">Sparrow</a> › <a href="../">Guides</a></div><article>
<h1>{esc(p['title'])}</h1><div class="meta">Updated {pretty} · {p.get('minutes', 5)} min read · Sparrow guides</div>
{toc(body)}{body}{faq_html}{appbox(part)}</article>
<h2 style="font-size:24px;margin-top:40px">Related guides</h2><div class="postlist">{rel_html}</div><div style="height:40px"></div></main>"""
    out = ROOT / 'blog' / slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(path=f'blog/{slug}/', title=(p["title"] if len(p["title"]) > 55 else f"{p['title']} | Sparrow"), description=p['description'], body=html_body, schema=ld, kind='article'))


def build_blog_index(posts):
    cards = ''.join(f'<a class="post" href="{q["slug"]}/"><img src="../img/{PARTS.get(q.get("part","any"), PARTS["any"])[1]}.webp" alt="" width="54" height="54"><h3>{esc(q["title"])}</h3><p>{esc(q["description"])}</p></a>' for q in posts)
    ld = [ORG_LD, {'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Sparrow guides', 'url': BASE + '/blog/',
                   'blogPost': [{'@type': 'BlogPosting', 'headline': q['title'], 'url': f'{BASE}/blog/{q["slug"]}/', 'datePublished': q['date']} for q in posts]}]
    body = f"""<main class="wrap"><section><h1 style="font-size:40px;margin:0 0 8px">Replacement part guides</h1>
<p class="sub">How to identify and measure the household parts that wear out: tap cartridges, euro cylinder locks, uPVC window and door handles, shower seals and window hinges. Plain sizes, no guesswork.</p>
<div class="postlist">{cards}</div></section></main>"""
    (ROOT / 'blog').mkdir(exist_ok=True)
    (ROOT / 'blog' / 'index.html').write_text(page(path='blog/', title='Replacement part guides: sizes, measuring and identification | Sparrow',
                                                   description='Guides to identifying and measuring tap cartridges, euro cylinders, uPVC window and door handles, shower seals and window hinges, with UK size charts.',
                                                   body=body, schema=ld))


HOME_FAQ = [
    ('What does Sparrow do?', 'Sparrow identifies worn household parts from a photo and tells you the exact replacement to buy. Put a £1 coin next to the part for scale, take a photo, and Sparrow names the part type, estimates its key measurements and shows the matching specification with what to check before you order.'),
    ('Which parts can Sparrow identify?', 'Six common household parts: tap cartridges (single-lever mixer cartridges and quarter-turn valves), euro cylinder locks, uPVC window handles, shower door seals, uPVC and internal door handles, and window hinges (friction stays).'),
    ('Why do I need a £1 coin in the photo?', 'A photo has no sense of scale. The current UK £1 coin is 23.43 mm across, so placing one next to the part gives Sparrow a known size to measure against.'),
    ('Is Sparrow free?', 'Yes. The parts library, the size finder and your first photo scan are free. Sparrow Pro adds unlimited photo scans, alternative matches and unlimited saved parts.'),
    ('Does Sparrow give repair advice?', 'No. Sparrow matches replacement parts and shows where to buy them. Always compare the new part with your old one before fitting it, and use a qualified tradesperson if you are unsure.'),
    ('Is Sparrow available on Android?', 'Sparrow is on iPhone first, in the UK. Android is planned.'),
]


def build_home(posts):
    parts = [('tap', 'Tap cartridges', 'Mixer cartridges by width, quarter-turn valves by spline count'),
             ('cylinder', 'Euro cylinder locks', 'Outside/inside length from the fixing screw, e.g. 35/45'),
             ('window', 'uPVC window handles', 'Espag, cranked and cockspur, by spindle length'),
             ('handle', 'Door handles', 'uPVC lever/lever and lever/pad by PZ and screw centres'),
             ('seal', 'Shower door seals', 'Bubble, fin, magnetic and drip, by glass thickness'),
             ('hinge', 'Window hinges', 'Side-hung and top-hung friction stays by length and stack height')]
    guide_for = {q.get('part'): q['slug'] for q in posts}
    part_cards = ''.join(
        f'<a class="card part" href="blog/{guide_for.get(k, "")}/"><img src="img/{PARTS[k][1]}.webp" alt="{esc(n)}" width="64" height="64"><div><b>{esc(n)}</b><span>{esc(d)}</span></div></a>'
        for k, n, d in parts)
    latest = ''.join(f'<a class="post" href="blog/{q["slug"]}/"><img src="img/{PARTS.get(q.get("part","any"), PARTS["any"])[1]}.webp" alt="" width="54" height="54"><h3>{esc(q["title"])}</h3><p>{esc(q["description"])}</p></a>' for q in posts[:4])
    faq = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in HOME_FAQ)
    ld = [ORG_LD, APP_LD, {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in HOME_FAQ]},
          {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Sparrow', 'url': BASE + '/'}]
    body = f"""<div class="hero"><div class="wrap"><div><h1>Snap the broken part.<br>Get the exact replacement.</h1>
<p class="lead">Put a £1 coin next to a worn tap cartridge, lock, window handle, shower seal or hinge. Sparrow names the part, measures it and shows the right one to buy.</p>
{app_badge('btn white')}<div class="badges"><span>Free to start</span><span>No account needed</span><span>Made for UK homes</span></div><div style="height:40px"></div></div>
<div class="shot"><img src="img/shot-result.webp" alt="Sparrow showing a matched 35/45 euro cylinder with its measurements" width="330" height="600"></div></div></div>
<main><section id="how"><div class="wrap"><h2>How it works</h2><p class="sub">From broken part to the right replacement in under a minute.</p>
<div class="steps"><div class="card"><h3>Snap</h3><p>Photograph the part next to a £1 coin. The coin gives Sparrow the scale.</p></div>
<div class="card"><h3>Match</h3><p>Sparrow names the part type and the exact spec, with its key measurements.</p></div>
<div class="card"><h3>Check</h3><p>A short list of what to compare with your old part before you buy.</p></div>
<div class="card"><h3>Buy &amp; save</h3><p>Search Screwfix, Toolstation or Amazon in one tap, and save the part in My Home for next time.</p></div></div></div></section>
<section style="background:var(--card)"><div class="wrap"><h2>Six parts that wear out in every home</h2><p class="sub">Each comes in near-identical sizes, which is why the wrong one so often arrives. Tap a part for its size guide.</p>
<div class="grid3">{part_cards}</div></div></section>
<section><div class="wrap grid2" style="align-items:center"><div><h2>No photo? Use the size finder</h2><p class="sub">Answer a few questions about the part and Sparrow narrows it down to the exact spec. Free, and no photo needed.</p>{app_badge()}</div>
<div><img src="img/shot-finder.webp" alt="Sparrow size finder asking about a window handle" width="330" height="600" style="display:block;margin:0 auto;width:300px;border-radius:30px;box-shadow:0 10px 40px rgba(0,0,0,.12)"></div></div></section>
<section style="background:var(--card)"><div class="wrap"><h2>Replacement part guides</h2><p class="sub">Size charts and measuring guides for every part Sparrow covers.</p><div class="postlist">{latest}</div>
<p style="margin-top:20px"><a href="blog/">All guides →</a></p></div></section>
<section><div class="narrow faq"><h2>Questions</h2>{faq}</div></section>
<section><div class="wrap"><div class="cta"><img src="img/mascot.webp" alt="" width="110"><div><h2>Stop guessing sizes</h2><p>Free on iPhone. Your first photo scan is on us.</p>{app_badge('btn white')}</div></div></div></section></main>"""
    (ROOT / 'index.html').write_text(page(path='', title='Sparrow: identify any replacement part from a photo | Tap cartridges, euro cylinders, window handles',
                                          description='Snap a worn tap cartridge, euro cylinder lock, uPVC window or door handle, shower seal or window hinge next to a £1 coin. Sparrow identifies the exact replacement. Free on iPhone.',
                                          body=body, schema=ld))


def build_support():
    body = """<main class="narrow" style="padding-top:30px;padding-bottom:50px"><h1>Sparrow support</h1>
<p>Sparrow identifies worn household parts from a photo (tap cartridges, euro cylinder locks, uPVC window and door handles, shower seals and window hinges) and shows the exact replacement to buy.</p>
<h2>Contact</h2><p>Email <a href="mailto:support@thinkingai.co.nz">support@thinkingai.co.nz</a>. We reply within two working days.</p>
<h2>Subscriptions</h2><p>Sparrow Pro is sold through the App Store. To cancel or change a plan, open Settings on your iPhone, tap your name, then Subscriptions. To restore a purchase on a new phone, open Sparrow &gt; Settings &gt; Restore purchases.</p>
<h2>Your data</h2><p>Photos are used only to identify the part and are not stored on our servers. Saved parts stay on your phone. See the <a href="../privacy/">privacy policy</a>.</p>
<h2>Safety</h2><p>Sparrow matches parts only and gives no repair advice. Compare the new part with your old one before fitting, and use a qualified tradesperson if you are unsure.</p></main>"""
    (ROOT / 'support').mkdir(exist_ok=True)
    (ROOT / 'support' / 'index.html').write_text(page(path='support/', title='Sparrow support', description='Contact Sparrow support, manage your subscription and find answers.', body=body, schema=[ORG_LD]))


def build_feeds(posts):
    urls = ['', 'blog/', 'support/', 'privacy/', 'terms/'] + [f'blog/{p["slug"]}/' for p in posts]
    mod = {f'blog/{p["slug"]}/': p.get('updated', p['date']) for p in posts}
    sm = ''.join(f'<url><loc>{BASE}/{u}</loc><lastmod>{mod.get(u, TODAY)}</lastmod></url>' for u in urls)
    (ROOT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
    items = ''.join(f'<item><title>{esc(p["title"])}</title><link>{BASE}/blog/{p["slug"]}/</link><guid>{BASE}/blog/{p["slug"]}/</guid><description>{esc(p["description"])}</description><pubDate>{date.fromisoformat(p["date"]).strftime("%a, %d %b %Y")} 08:00:00 GMT</pubDate></item>' for p in posts)
    (ROOT / 'blog' / 'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Sparrow guides</title><link>{BASE}/blog/</link><description>Replacement part sizes and measuring guides</description><language>en-gb</language>{items}</channel></rss>\n')
    lines = ['# Sparrow', '', '> Sparrow is an iPhone app (UK) that identifies worn household parts from a photo taken next to a £1 coin and names the exact replacement: tap cartridges, euro cylinder locks, uPVC window handles, door handles, shower door seals and window hinges (friction stays). Free to download; first photo scan free.', '',
             f'- App Store: {APP_URL}', f'- Support: {BASE}/support/', '', '## Guides', '']
    lines += [f'- [{p["title"]}]({BASE}/blog/{p["slug"]}/): {p["description"]}' for p in posts]
    (ROOT / 'llms.txt').write_text('\n'.join(lines) + '\n')


def main():
    posts = read_posts()
    for p in posts:
        build_post(p, posts)
    build_blog_index(posts)
    build_home(posts)
    build_support()
    build_feeds(posts)
    (ROOT / '.nojekyll').write_text('')
    print(f'built home, support, blog index and {len(posts)} posts')


if __name__ == '__main__':
    main()
