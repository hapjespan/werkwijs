"""Maakt de pagina's van AI 101 uit ai101_inhoud.py. Draai na elke wijziging: python3 bouw/ai101.py
Schrijft ai-101/index.html, ai-101/<les>/index.html, en werkt sitemap.xml en llms.txt bij. De deelbeelden maakt ai101_beeld.py."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ai101_inhoud import P, HUB, DATUM, VERWANT, CONTROLE
W = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://werkwijs.app/'
N = len(P)
MAAND = 'januari februari maart april mei juni juli augustus september oktober november december'.split()
def datum_nl(x): j, m, d = x.split('-'); return f'{int(d)} {MAAND[int(m) - 1]} {j}'
esc = lambda t: html.escape(t, quote=True)
wanneer = lambda p: p.get('datum', DATUM)
NIEUW = {'ai-modellen-effort-tokens', 'artefacten', 'claude-widgets', 'claude-cowork', 'md-bestanden', 'eerste-skill-maken', 'orchestrator-agents-sessies', 'parallel-werken', 'loops-human-in-the-loop', 'controles-inbouwen', 'online-documentatie'}
sinds = lambda p: '2026-12-29' if p['slug'] in NIEUW else '2026-12-28'
def quotes(t): return re.sub(r'"([^"]*)"', '“\\1”', t).replace("'", '’')
def inl(t):
    t = html.escape(quotes(t), quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{m[2]}"' + (' rel="noopener"' if m[2].startswith('http') else '') + f'>{m[1]}</a>', t)
def kop(t): return re.sub(r'\*(.+?)\*', r'<mark>\1</mark>', html.escape(quotes(t), quote=False))
kaal = lambda t: re.sub(r'\*\*?|\[([^\]]+)\]\([^)]+\)', lambda m: m[1] or '', t)
def anker(t): return re.sub(r'[^a-z0-9]+', '-', kaal(t).lower().replace("'", '')).strip('-')[:50].strip('-')
url = lambda p: SITE + 'ai-101/' + (p['slug'] + '/' if p['slug'] else '')
sjabloon = (W / 'prompts/sjabloon/index.html').read_text()
META = re.search(r'<!-- Werkwijs meten.*?</script>', sjabloon, re.S)[0]

CSS = """
:root{--ground:#F6EDE4;--surface:#FFFBF6;--ink:#17171C;--muted:#55555C;--line:#D9CEC2;--accent:#FE551C;--accent-text:#B53A0B;--on-dark:#fff;--display:"Poppins",system-ui,sans-serif;--body:"Inter",system-ui,sans-serif;--pad:40px}
*{margin:0;box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-top:24px;scroll-behavior:smooth}
body{background:var(--ground);color:var(--ink);font-family:var(--body);font-size:18px;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:inherit;text-underline-offset:3px}
:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
::selection{background:var(--ink);color:var(--ground)}
.wrap{max-width:1160px;margin:0 auto;padding:0 var(--pad)}
.skip{position:absolute;left:-9999px;top:0;background:var(--ink);color:#fff;padding:12px 16px;z-index:20}
.skip:focus{left:8px;top:8px}
.nav{display:flex;align-items:center;justify-content:space-between;gap:8px 24px;flex-wrap:wrap;padding:12px 0;border-bottom:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:10px;font-family:var(--display);font-weight:800;font-size:22px;letter-spacing:-.03em;text-decoration:none;min-height:44px}
.brand img{border-radius:6px}
.navlinks{display:flex;align-items:center;gap:28px;margin-left:auto;font-size:15px;font-weight:500}
.navlinks a{text-decoration:none;padding:10px 0}
.navlinks a:hover,.navlinks [aria-current]{text-decoration:underline;text-underline-offset:4px}
.ig{display:inline-flex;align-items:center;justify-content:center;flex:none;width:44px;height:44px;border-radius:50%;border:2px solid var(--ink)}
.igi{display:block;width:22px;height:22px;background:currentColor;-webkit-mask:url(@@instagram.svg) center/contain no-repeat;mask:url(@@instagram.svg) center/contain no-repeat}
.ig:hover{background:var(--ink);color:#fff}
.iglink{display:inline-flex;align-items:center;gap:8px}.iglink .igi{width:20px;height:20px}
h1,h2,h3{font-family:var(--display);font-weight:800;text-wrap:balance}
h1{letter-spacing:-.035em;line-height:1.2;font-size:clamp(34px,4.6vw,56px)}
h2{letter-spacing:-.025em;line-height:1.15;font-size:clamp(25px,2.8vw,32px)}
h3{letter-spacing:-.02em;line-height:1.25;font-size:20px}
mark{background:var(--accent);color:#fff;border-radius:6px;padding:0 .14em;line-height:1;box-decoration-break:clone;-webkit-box-decoration-break:clone}
h1 mark,.rk mark{white-space:nowrap}
@media (max-width:380px){h1 mark,.rk mark{white-space:normal}}
p,li,dd{text-wrap:pretty}
.kruim{font-size:15px;color:var(--muted);padding-top:20px}
.kruim ol{list-style:none;padding:0;display:flex;flex-wrap:wrap;align-items:baseline;gap:0 8px}
.kruim li+li::before{content:"/";margin-right:8px}
.kruim a{display:inline-block;padding:6px 0}
.lbl{display:block;font-size:13px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent-text)}
.hero{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:32px 56px;align-items:center;padding:32px 0 56px}
.hero .lbl{margin-bottom:14px}
.antwoord{margin-top:24px;font-size:19px;line-height:1.55}
.bij{margin-top:16px;font-size:15px;color:var(--muted)}
.reel{background:var(--surface);border:1px solid var(--line);border-radius:20px;overflow:hidden;padding-bottom:26px}
.reel progress{display:block;width:100%;height:8px;border:0;background:var(--line);-webkit-appearance:none;appearance:none}
.reel progress::-webkit-progress-bar{background:var(--line)}
.reel progress::-webkit-progress-value{background:var(--accent)}
.reel progress::-moz-progress-bar{background:var(--accent)}
.reel>.lbl,.reel>.rk{margin-left:26px;margin-right:26px}
.reel>.lbl{margin-top:24px}
.rk{font-family:var(--display);font-weight:800;letter-spacing:-.03em;font-size:30px;line-height:1.25;margin-top:8px}
.reel dl{background:#fff;border:1px solid var(--line);border-radius:14px;margin:20px 26px 0;padding:4px 20px}
.reel dl div{display:grid;grid-template-columns:92px 1fr;gap:12px;padding:12px 0;align-items:baseline}
.reel dl div+div{border-top:1px solid var(--line)}
.reel dt{font-size:14px;font-weight:600;color:var(--accent-text)}
.reel dd{font-size:17px;font-weight:500;line-height:1.35}
.les{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:0 72px;border-top:1px solid var(--line);padding-top:48px}
.tekst{max-width:760px;grid-column:1;grid-row:1}
.toc{grid-column:2;grid-row:1;align-self:start;position:sticky;top:24px;font-size:15px}
.toc ul{list-style:none;padding:0;margin-top:8px}
.toc a{display:block;padding:7px 0;line-height:1.35;text-decoration:none}
.toc a:hover{text-decoration:underline}
.tekst section+section{margin-top:56px}
.tekst p,.tekst ul,.tekst ol{margin-top:16px}
.tekst ul,.tekst ol{padding-left:24px}
.tekst li{margin-top:10px;padding-left:4px}
.tekst li::marker{color:var(--accent-text);font-weight:600}
strong{font-weight:600}
table{width:100%;border-collapse:separate;margin-top:20px;background:var(--surface);border:1px solid var(--line);border-radius:14px;border-spacing:0;overflow:hidden;font-size:16px;line-height:1.45}
th,td{text-align:left;vertical-align:top;padding:14px 18px}
thead th{background:var(--ink);color:#fff;font-weight:600;font-size:15px}
tbody th{font-weight:600}
tbody tr+tr>*{border-top:1px solid var(--line)}
.vb{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px 24px;margin-top:20px}
.vb dt{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--accent-text)}
.vb dd{margin:4px 0 0}.vb dd+dt{margin-top:18px}
.prompt{background:var(--ink);color:#fff;border-radius:16px;padding:22px 24px 18px;margin-top:20px}
.prompt::before{content:"";display:block;width:42px;height:6px;margin-bottom:14px;background:radial-gradient(circle,#6B6B75 3px,transparent 3.5px) 0 0/14px 6px repeat-x}
.tekst .prompt p{margin-top:0}
.prompt :focus-visible{outline-color:#fff}
.pv{display:flex;align-items:center;gap:12px;margin-top:16px;min-height:44px}
.copy{font:inherit;font-size:15px;font-weight:600;color:inherit;background:none;border:1.5px solid currentColor;border-radius:999px;padding:0 18px;min-height:44px;cursor:pointer}
.copy:hover{background:#fff;color:var(--ink);border-color:#fff}.copied{font-size:15px}
.faq{margin-top:12px}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:24px;padding:18px 0}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";font-weight:500;font-size:22px;line-height:1}
.faq details[open] summary::after{content:"\\2212"}
.faq details p{margin:0;padding-bottom:20px;color:var(--muted)}
.bron{font-size:16px}
.tekst .klein{font-size:15px;color:var(--muted)}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:10px 26px;border-radius:999px;border:2px solid var(--ink);background:var(--ink);color:#fff;font-weight:600;font-size:17px;line-height:1.3;text-decoration:none}
.btn:hover{background:#34343C}.btn.ghost{background:none;color:var(--ink)}.btn.ghost:hover{background:var(--ink);color:#fff}
.knoppen{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.band{background:var(--ink);color:#fff;border-radius:20px;padding:44px 48px;margin-top:80px;display:grid;gap:8px}
.band .lbl{color:#FF8A5E}
.band p{color:#C9C9D1;max-width:620px}
.band .btn{background:#fff;border-color:#fff;color:var(--ink)}.band .btn:hover{background:var(--ground)}
.band .btn.ghost{background:none;color:#fff}.band .btn.ghost:hover{background:#fff;color:var(--ink)}
.band :focus-visible{outline-color:#fff}
.band .ook{margin-top:16px;font-size:16px}
.ver{list-style:none;padding:0;margin-top:20px;border-top:1px solid #44444D;font-size:16px;color:#C9C9D1}
.ver li{border-bottom:1px solid #44444D;padding:10px 0;line-height:1.5}
.ver a{color:#fff;font-weight:600}.ook a{display:inline-block;color:#fff}
.groep{border-top:1px solid var(--line);padding:48px 0 0;display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:20px 56px}
.groep+.groep{margin-top:56px}
.groep>div>p{color:var(--muted);margin-top:10px}
.lessen{list-style:none;padding:0;background:var(--surface);border:1px solid var(--line);border-radius:20px;overflow:hidden}
.lessen li+li{border-top:1px solid var(--line)}
.lessen a{display:grid;grid-template-columns:44px 1fr;gap:2px 12px;padding:20px 24px;text-decoration:none}
.lessen a:hover{background:#fff}
.lessen .nr{font-weight:600;color:var(--accent-text);line-height:1.6;font-size:16px}
.lessen a p{grid-column:2;color:var(--muted);font-size:16px;line-height:1.5}
.termen{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 48px}
.termen div{border-top:1px solid var(--line);padding:16px 0}
.termen dt{font-weight:600}.termen dd{color:var(--muted);font-size:16px}
.breed{border-top:1px solid var(--line);margin-top:56px;padding-top:48px}
.breed h2+*{margin-top:20px}
.breed .faq{max-width:820px}
.foot{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px 24px;padding:32px 0 56px;margin-top:64px;border-top:1px solid var(--line);font-size:15px;color:var(--muted)}
.foot nav{display:flex;gap:4px 20px;flex-wrap:wrap;align-items:center}
.foot a{padding:10px 0}
@media (max-width:960px){
.hero{grid-template-columns:minmax(0,1fr);padding:24px 0 40px}
.les{grid-template-columns:minmax(0,1fr);padding-top:32px}
.tekst{grid-row:2}
.toc{grid-column:1;position:static;margin-bottom:40px}
.groep{grid-template-columns:minmax(0,1fr)}
}
@media (max-width:640px){
:root{--pad:20px}
body{font-size:17px}
.nav{gap:0 12px}
.navlinks{width:100%;gap:22px}
.navlinks{order:3}
.antwoord{font-size:18px}
.tekst section+section{margin-top:44px}
.termen{grid-template-columns:minmax(0,1fr)}
.band{padding:32px 24px;margin-top:56px}
.btn{width:100%}
.lessen a{padding:18px;grid-template-columns:32px 1fr}
.reel>.lbl,.reel>.rk{margin-left:20px;margin-right:20px}
.reel dl{margin:18px 20px 0;padding:4px 16px}
.reel dl div{grid-template-columns:82px 1fr}
table,tbody,tr,th,td{display:block}
thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
tbody tr{padding:16px 18px}
tbody tr+tr{border-top:1px solid var(--line)}
tbody tr+tr>*{border-top:0}
th,td{padding:0}
tbody th{font-size:17px}
td{margin-top:6px}
td::before,th[data-kop]::before{content:attr(data-kop);display:block;font-size:14px;font-weight:400;color:var(--muted)}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
""".strip()

def blok(b):
    s = b[0]
    if s == 'p': return f'<p>{inl(b[1])}</p>'
    if s in ('ul', 'ol'): return f'<{s}>' + ''.join(f'<li>{inl(x)}</li>' for x in b[1]) + f'</{s}>'
    if s == 'prompt': return f'<div class="prompt"><p>{esc(b[1])}</p><div class="pv"><button class="copy" type="button" data-copy="{esc(b[1])}" hidden>Kopieer</button><span class="copied" role="status"></span></div></div>'
    if s == 'vb': return '<dl class="vb">' + ''.join(f'<dt>{inl(a)}</dt><dd>{inl(t)}</dd>' for a, t in b[1]) + '</dl>'
    if s == 'tabel':
        k = b[1]
        eerste = f' data-kop="{esc(k[0])}"' if k[0] in ('Je typt', 'Vage controle', 'Kan tegelijk') else ''   # op mobiel ook boven de eerste kolom een kopje
        rollen = lambda r: f' role="{r}"'   # rollen blijven zo ook op mobiel staan, waar de tabel als blokken wordt getoond
        return f'<table{rollen("table")}><thead{rollen("rowgroup")}><tr{rollen("row")}>' + ''.join(f'<th scope="col"{rollen("columnheader")}>{inl(x) or "Onderdeel"}</th>' for x in k) + f'</tr></thead><tbody{rollen("rowgroup")}>' + ''.join(
            f'<tr{rollen("row")}><th scope="row"{rollen("rowheader")}{eerste}>{inl(r[0])}</th>' + ''.join(f'<td{rollen("cell")} data-kop="{esc(quotes(h))}">{inl(c)}</td>' for h, c in zip(k[1:], r[1:])) + '</tr>' for r in b[2]) + '</tbody></table>'
    raise ValueError(s)
def kaart(p, nr):
    l, k, rijen = p['kaart']
    balk = f'<progress max="{N}" value="{nr}" aria-label="Les {nr} van {N}"></progress>' if nr else f'<progress max="{N}" value="{N}" aria-label="{N} lessen"></progress>'
    return f'<aside class="reel" aria-label="In beeld">{balk}<span class="lbl">{inl(l)}</span><p class="rk">{kop(k)}</p><dl>' + ''.join(f'<div><dt>{inl(a)}</dt><dd>{inl(t)}</dd></div>' for a, t in rijen) + '</dl></aside>'
def faq(p): return '<div class="faq">' + ''.join(f'<details><summary><h3>{inl(v)}</h3></summary><p>{inl(a)}</p></details>' for v, a in p['faq']) + '</div>'

ORG = {'@type': 'Organization', '@id': SITE + '#organisatie', 'name': 'Werkwijs', 'url': SITE, 'logo': {'@type': 'ImageObject', 'url': SITE + 'logo-512.png', 'width': 512, 'height': 512}, 'sameAs': ['https://www.instagram.com/werkwijs/']}
WEB = {'@type': 'WebSite', '@id': SITE + '#website', 'name': 'Werkwijs', 'url': SITE, 'inLanguage': 'nl', 'publisher': {'@id': ORG['@id']}}
def ld(p, nr):
    u, beeld = url(p), {'@type': 'ImageObject', 'url': SITE + f'ai-101/beeld/{p["slug"] or "ai-101"}.png', 'width': 1200, 'height': 630}
    kruim = [('Werkwijs', SITE), ('AI 101', url(HUB))] + ([(p['kort'], u)] if nr else [])
    reeks = {'@type': 'DefinedTermSet', '@id': url(HUB) + '#begrippen', 'name': 'AI-begrippen in gewone taal', 'url': url(HUB) + '#begrippen'}
    pagina = {'@type': 'WebPage' if nr else 'CollectionPage', '@id': u + '#pagina', 'url': u, 'name': p['title'], 'description': p['oms'], 'inLanguage': 'nl', 'isPartOf': {'@id': WEB['@id']}, 'breadcrumb': {'@id': u + '#kruimel'}, 'primaryImageOfPage': beeld, 'datePublished': sinds(p), 'dateModified': wanneer(p), 'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['h1', '.antwoord']}}
    g = [ORG, WEB, pagina, {'@type': 'BreadcrumbList', '@id': u + '#kruimel', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': a} for i, (n, a) in enumerate(kruim, 1)]}]
    if nr:
        pagina['mainEntity'] = {'@id': u + '#artikel'}
        art = {'@type': ['Article', 'LearningResource'], '@id': u + '#artikel', 'headline': quotes(kaal(p['h1'])), 'description': p['oms'], 'abstract': quotes(p['antwoord']), 'image': beeld, 'inLanguage': 'nl', 'datePublished': sinds(p), 'dateModified': wanneer(p), 'author': {'@id': ORG['@id']}, 'publisher': {'@id': ORG['@id']}, 'mainEntityOfPage': {'@id': pagina['@id']}, 'isPartOf': {'@id': url(HUB) + '#lessen'}, 'position': nr, 'learningResourceType': 'Uitleg', 'educationalLevel': 'Beginner', 'isAccessibleForFree': True, 'articleSection': p['groep'], 'about': p['kort']}
        if p.get('bronnen'): art['citation'] = [{'@type': 'WebPage', 'name': n, 'url': a} for n, a in p['bronnen']]
        g.append(art)
        t = {'wat-is-ai': 'AI (kunstmatige intelligentie)', 'wat-is-een-ai-agent': 'AI-agent', 'wat-is-een-skill': 'AI-skill', 'wat-is-mcp': 'MCP (Model Context Protocol)', 'ai-wet': 'AI-wet (AI Act)', 'artefacten': 'Artefact', 'md-bestanden': 'MD-bestand (Markdown)', 'claude-cowork': 'Claude Cowork'}.get(p['slug'])
        if t:
            g.append({'@type': 'DefinedTerm', '@id': u + '#begrip', 'name': t, 'description': quotes(p['antwoord']), 'url': u, 'inDefinedTermSet': {'@id': reeks['@id']}})
            art['about'] = {'@id': u + '#begrip'}
        stap = [b[1] for b in p['blokken'] if b[0] == 'h2' and re.match(r'Stap \d+: ', b[1])]
        if stap:
            tekst = {}
            for b in p['blokken']:
                if b[0] == 'h2': nu = b[1]; tekst[nu] = []
                elif b[0] in ('p', 'prompt'): tekst[nu].append(quotes(kaal(b[1])))
                elif b[0] in ('ol', 'ul'): tekst[nu] += [quotes(kaal(x)) for x in b[1]]
                elif b[0] == 'vb': tekst[nu] += [f'{a}: {quotes(kaal(x))}' for a, x in b[1]]
            g.append({'@type': 'HowTo', '@id': u + '#stappen', 'name': quotes(kaal(p['h1'])), 'description': p['oms'], 'inLanguage': 'nl', 'isPartOf': {'@id': pagina['@id']}, 'step': [{'@type': 'HowToStep', 'position': i, 'name': s.split(': ', 1)[1].capitalize(), 'text': ' '.join(tekst[s]), 'url': u + '#' + anker(s)} for i, s in enumerate(stap, 1)]})
    else:
        pagina['mainEntity'] = {'@id': u + '#lessen'}
        g += [{'@type': ['ItemList', 'CreativeWorkSeries'], '@id': u + '#lessen', 'name': 'AI 101', 'description': p['oms'], 'numberOfItems': N, 'itemListOrder': 'https://schema.org/ItemListOrderAscending', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': x['kort'], 'url': url(x)} for i, x in enumerate(P, 1)]},
              {**reeks, 'inLanguage': 'nl', 'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': n, 'description': o} for n, o in p['begrippen']]}]
    g.append({'@type': 'FAQPage', '@id': u + '#vragen', 'isPartOf': {'@id': pagina['@id']}, 'inLanguage': 'nl', 'mainEntity': [{'@type': 'Question', 'name': quotes(v), 'acceptedAnswer': {'@type': 'Answer', 'text': quotes(a)}} for v, a in p['faq']]})
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

def schil(p, nr, midden):
    los = p is CONTROLE   # losse pagina binnen AI 101, geen les
    r = '../../' if nr or los else '../'
    og = f'{SITE}ai-101/beeld/{"ai-101" if los else p["slug"] or "ai-101"}.png'
    vv = (f'<link rel="prev" href="{url(P[nr-2]) if nr > 1 else url(HUB)}">\n' + (f'<link rel="next" href="{url(P[nr])}">\n' if nr < N else '')) if nr else ''
    kr = f'<li><a href="{r}">Werkwijs</a></li>' + (f'<li><a href="../">AI 101</a></li><li aria-current="page">{inl(p["kort"])}</li>' if nr or los else '<li aria-current="page">AI 101</li>')
    cur = '' if nr or los else ' aria-current="page"'
    return f'''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
{META}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["title"])}</title>
<meta name="description" content="{esc(p["oms"])}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="canonical" href="{url(p)}">
{vv}<meta property="og:title" content="{esc(quotes(kaal(p["h1"])))}">
<meta property="og:description" content="{esc(p["oms"])}">
<meta property="og:type" content="{"article" if nr else "website"}">
<meta property="og:url" content="{url(p)}">
<meta property="og:site_name" content="Werkwijs">
<meta property="og:locale" content="nl_NL">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(quotes(kaal(p["h1"])))}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F6EDE4">
<link rel="icon" type="image/png" sizes="192x192" href="{r}favicon.png">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="stylesheet" href="{r}fonts/fonts.css?v=2">
<link rel="stylesheet" href="{r}meten.css?v=1">
<style>
{CSS.replace("@@", r)}
</style>
<script type="application/ld+json">{ld_los(p) if los else ld(p, nr)}</script>
</head>
<body data-thema="ai-101{"-" + p["slug"] if nr or los else ""}">
<a class="skip" href="#inhoud">Naar de inhoud</a>
<div class="wrap">
<header class="nav">
<a class="brand" href="{r}"><img src="{r}logo.png" width="32" height="32" alt="">Werkwijs</a>
<nav class="navlinks" aria-label="Hoofdmenu"><a href="{"../" if nr or los else "./"}"{cur}>AI 101</a><a href="{r}#prompts">Prompts</a><a href="{r}#blauwdrukken">Blauwdrukken</a></nav><a class="ig" href="https://www.instagram.com/werkwijs" rel="noopener" aria-label="Werkwijs op Instagram"><span class="igi"></span></a>
</header>
<nav class="kruim" aria-label="Kruimelpad"><ol>{kr}</ol></nav>
<main id="inhoud">
{midden}
</main>
<footer class="foot"><span>Werkwijs · AI in gewone taal</span><nav aria-label="Voet"><a href="{r}privacy.html">Privacy</a><a href="{r}voorwaarden.html">Voorwaarden</a><a href="{r}privacy.html#cookies">Cookies en AVG</a><a class="iglink" href="https://www.instagram.com/werkwijs" rel="noopener"><span class="igi" aria-hidden="true"></span>Instagram: @werkwijs</a></nav></footer>
</div>
<script src="{r}prompts/kopieer.js?v=1" defer></script>
<script src="{r}meten.js?v=7" data-wortel="{r}" defer></script>
</body>
</html>
'''

def les(p, nr):
    delen, toc = [], []
    for b in p['blokken']:
        if b[0] == 'h2':
            a = anker(b[1]); toc.append((a, b[1])); delen.append([f'<section id="{a}"><h2>{inl(b[1])}</h2>'])
        else: delen[-1].append(blok(b))
    lijf = '\n'.join('\n'.join(x) + '</section>' for x in delen)
    lijf += f'\n<section id="vragen"><h2>Veelgestelde vragen</h2>{faq(p)}</section>'
    slot = ''
    if p.get('bronnen'): slot += '<h2>Bronnen</h2><ul class="bron">' + ''.join(f'<li><a href="{esc(a)}" rel="noopener">{inl(n)}</a></li>' for n, a in p['bronnen']) + '</ul>'
    slot += f'<p class="klein">Bijgewerkt op <time datetime="{wanneer(p)}">{datum_nl(wanneer(p))}</time>. Deze uitleg is <a href="../zo-controleren-we/">gemaakt met hulp van AI</a>' + (', en de feiten zijn vergeleken met openbare bronnen.' if p.get('bronnen') else '.') + (' Dit is algemene uitleg en geen juridisch advies.' if p.get('juridisch') else '') + ' Zie je een fout? Mail <a href="mailto:info@boxme.nl?subject=AI%20101">info@boxme.nl</a>.</p>'
    lijf += f'\n<section id="bronnen">{slot}</section>'
    toc += [('vragen', 'Veelgestelde vragen')]
    t = '<nav class="toc" aria-label="In deze les"><span class="lbl">In deze les</span><ul>' + ''.join(f'<li><a href="#{a}">{inl(x)}</a></li>' for a, x in toc) + '</ul></nav>'
    v = P[nr] if nr < N else None
    L = {x['slug']: x for x in P}
    rij = ([f'<li>Vorige les: <a href="../{P[nr-2]["slug"]}/">{inl(P[nr-2]["kort"])}</a></li>'] if nr > 1 else []) + [f'<li><a href="../{s}/">{inl(L[s]["kort"])}</a>: {inl(w)}</li>' for s, w in VERWANT[p['slug']]]
    ver = '<ul class="ver" aria-label="Verder lezen">' + ''.join(rij) + '</ul>'
    band = (f'<section class="band" id="volgende" data-ww-einde><span class="lbl">Les {nr + 1} van {N}</span><h2>{inl(v["kort"])}</h2><p>{inl(v["oms"])}</p><div class="knoppen"><a class="btn" href="../{v["slug"]}/">Volgende les</a><a class="btn ghost" href="../">Alle lessen</a></div>{ver}<p class="ook">Elke week staan er 3 prompts voor je werk klaar. <a href="../../#prompts">Kopieer ze gratis</a> of <a href="https://www.instagram.com/werkwijs" rel="noopener">volg @werkwijs</a>.</p></section>' if v else
            f'<section class="band" id="volgende" data-ww-einde><span class="lbl">Klaar</span><h2>Je snapt het nu.</h2><p>{N} lessen verder. Tijd om het te gebruiken: elke week staan er 3 nieuwe prompts op @werkwijs.</p><div class="knoppen"><a class="btn" href="../../#prompts">Naar de prompts</a><a class="btn ghost" href="https://www.instagram.com/werkwijs" rel="noopener">Volg @werkwijs</a></div>{ver}</section>')
    return schil(p, nr, f'<div class="hero"><div><span class="lbl">AI 101 · Les {nr} van {N}</span><h1>{kop(p["h1"])}</h1><p class="antwoord">{inl(p["antwoord"])}</p></div>{kaart(p, nr)}</div>\n<div class="les">{t}\n<article class="tekst">\n{lijf}\n</article></div>\n{band}')

def ld_los(p):
    u = url(p)
    kruim = [('Werkwijs', SITE), ('AI 101', url(HUB)), (p['kort'], u)]
    g = [ORG, WEB, {'@type': 'WebPage', '@id': u + '#pagina', 'url': u, 'name': p['title'], 'description': p['oms'], 'inLanguage': 'nl', 'isPartOf': {'@id': WEB['@id']}, 'breadcrumb': {'@id': u + '#kruimel'}, 'datePublished': p['datum'], 'dateModified': p['datum'], 'publisher': {'@id': ORG['@id']}},
         {'@type': 'BreadcrumbList', '@id': u + '#kruimel', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': a} for i, (n, a) in enumerate(kruim, 1)]}]
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

def controle():
    p, delen = CONTROLE, []
    for b in p['blokken']:
        if b[0] == 'h2': delen.append([f'<section id="{anker(b[1])}"><h2>{inl(b[1])}</h2>'])
        else: delen[-1].append(blok(b).replace('info@boxme.nl', '<a href="mailto:info@boxme.nl?subject=AI%20101">info@boxme.nl</a>'))
    lijf = '\n'.join('\n'.join(x) + '</section>' for x in delen)
    band = '<section class="band" id="volgende"><span class="lbl">AI 101</span><h2>Terug naar de lessen</h2><div class="knoppen"><a class="btn" href="../">Alle lessen</a></div></section>'
    return schil(p, 0, f'<div class="hero"><div><span class="lbl">AI 101</span><h1>{kop(p["h1"])}</h1><p class="antwoord">{inl(p["antwoord"])}</p></div></div>\n<div class="les"><article class="tekst">\n{lijf}\n<p class="klein">Bijgewerkt op <time datetime="{p["datum"]}">{datum_nl(p["datum"])}</time>.</p></article></div>\n{band}')

def hub():
    p, g, nr = HUB, '', 0
    for naam, om in p['groepen'].items():
        g += f'<section class="groep" id="{anker(naam)}"><div><h2>{naam}</h2><p>{om}</p></div><ol class="lessen">'
        for x in P:
            if x['groep'] == naam:
                nr += 1; g += f'<li><a href="{x["slug"]}/"><span class="nr">{nr:02d}</span><h3>{inl(x["kort"])}</h3><p>{inl(x["oms"])}</p></a></li>'
        g += '</ol></section>\n'
    assert nr == N
    term = '<section class="breed" id="begrippen"><h2>De begrippen in één zin</h2><dl class="termen">' + ''.join(f'<div><dt>{inl(a)}</dt><dd>{inl(t)}</dd></div>' for a, t in p['begrippen']) + '</dl></section>'
    v = f'<section class="breed" id="vragen"><h2>Veelgestelde vragen</h2>{faq(p)}</section>'
    band = '<section class="band" id="volgende" data-ww-einde><span class="lbl">Elke week</span><h2>Liever meteen doen?</h2><p>Op @werkwijs staan elke week 3 prompts voor je werk. Kopiëren doe je hier.</p><div class="knoppen"><a class="btn" href="../#prompts">Naar de prompts</a><a class="btn ghost" href="https://www.instagram.com/werkwijs" rel="noopener">Volg @werkwijs</a></div></section>'
    return schil(p, 0, f'<div class="hero"><div><span class="lbl">AI 101 · Gratis · {N} lessen</span><h1>{kop(p["h1"])}</h1><p class="antwoord">{inl(p["antwoord"])}</p><div class="knoppen"><a class="btn" href="{P[0]["slug"]}/">Begin bij les 1</a></div></div>{kaart(p, 0)}</div>\n{g}{term}\n{v}\n{band}')

# Een les die een nieuw adres kreeg: op het oude adres blijft een pagina staan die doorstuurt, met alles achter het vraagteken erbij.
# De server kan zelf niet doorverwijzen. Deze pagina heeft noindex en komt dus niet in de sitemap.
OUD = {'ai-en-privacy': 'klantgegevens-in-ai-chats'}
def door(nieuw):
    p = next(x for x in P if x['slug'] == nieuw)
    return f'''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Verhuisd: {esc(p["kort"])} | Werkwijs</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{url(p)}">
<script>location.replace('../{nieuw}/' + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0; url=../{nieuw}/">
</head>
<body>
<p>Deze les is verhuisd: <a href="../{nieuw}/">{inl(p["kort"])}</a>.</p>
</body>
</html>
'''

def main():
    doel = W / 'ai-101'
    for oud, nieuw in OUD.items():
        assert all(x['slug'] != oud for x in P), oud
        (doel / oud).mkdir(parents=True, exist_ok=True)
        (doel / oud / 'index.html').write_text(door(nieuw))
    for nr, p in enumerate(P, 1):
        (doel / p['slug']).mkdir(parents=True, exist_ok=True)
        (doel / p['slug'] / 'index.html').write_text(les(p, nr))
    (doel / 'index.html').write_text(hub())
    (doel / CONTROLE['slug']).mkdir(exist_ok=True)
    (doel / CONTROLE['slug'] / 'index.html').write_text(controle())
    alle = {x['slug'] for x in P}
    assert set(VERWANT) == alle and all(len(v) == 2 and s != k and s in alle for k, v in VERWANT.items() for s, _ in v)
    s = W / 'sitemap.xml'; t = re.sub(r'  <url><loc>[^<]*/ai-101/.*\n', '', s.read_text())
    s.write_text(t.replace('</urlset>', ''.join(f'  <url><loc>{url(x)}</loc><lastmod>{wanneer(x)}</lastmod></url>\n' for x in [HUB, CONTROLE] + P) + '</urlset>'))
    l = W / 'llms.txt'; t = re.sub(r'## AI 101\n.*?(?=## Weekthema)', '', l.read_text(), flags=re.S)
    deel = '## AI 101\n\nGratis uitleg over AI in gewone taal, ' + str(N) + ' lessen. Elke pagina begint met een kort antwoord.\n\n' + f'- [AI 101, overzicht]({url(HUB)}): alle lessen en een begrippenlijst\n- [{CONTROLE["kort"]}]({url(CONTROLE)}): hoe de feiten worden nagekeken\n' + ''.join(f'- [{quotes(x["kort"])}]({url(x)}): {quotes(x["antwoord"])}\n' for x in P) + '\n'
    l.write_text(t.replace('## Weekthema', deel + '## Weekthema', 1))
    # controles
    fout = []
    for x in [HUB, CONTROLE] + P:
        if len(x['title']) > 64: fout.append((x['slug'], 'title', len(x['title'])))
        if not 110 <= len(x['oms']) <= 160: fout.append((x['slug'], 'oms', len(x['oms'])))
        n = len(x['antwoord'].split())
        if not 35 <= n <= 75: fout.append((x['slug'], 'antwoord', n))
        if '\u2014' in json.dumps(x, ensure_ascii=False): fout.append((x['slug'], 'em-dash'))
    print(N + 1, 'paginas;', 'let op:' if fout else 'controles goed', *fout, sep='\n ' if fout else ' ')
if __name__ == '__main__': main()
