"""Maakt de themapagina's in prompts/<slug>/index.html uit de inhoud in bouw/themas/<slug>.json.
Gebruik vanuit de hoofdmap: python3 bouw/themapagina.py. De Worker laat een pagina pas door vanaf de maandag van het thema."""
import html, json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
B = 'https://werkwijs.app/'
basis = (root / 'privacy.html').read_text(encoding='utf-8')
meetblok = re.search(r'<!-- Werkwijs meten:.*?</script>\n', basis, re.S).group(0)
css = re.search(r'<style>\n(.*?)</style>', basis, re.S).group(1)
css += """.prompt{background:var(--ink);color:#fff;border-radius:16px;padding:22px 24px 18px;margin-top:20px}
.prompt::before{content:"";display:block;width:42px;height:6px;margin-bottom:12px;background:radial-gradient(circle,#6B6B75 3px,transparent 3.5px) 0 0/14px 6px repeat-x}
.prompt p{margin-top:0}.prompt :focus-visible{outline-color:#fff}
.pv{display:flex;align-items:center;gap:12px;margin-top:16px}
.copy{font:inherit;font-size:15px;font-weight:600;color:inherit;background:none;border:1.5px solid currentColor;border-radius:999px;padding:0 18px;min-height:44px;cursor:pointer}
.copy:hover{background:#fff;color:var(--ink);border-color:#fff}.copied{font-size:15px}
h3{font-size:16px;font-weight:600;margin-top:24px}h3+p,h3+ul{margin-top:6px}
.kader .vb{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--accent-text)}
.kader p+.vb{margin-top:20px}.kader .vb+p{margin-top:4px}
.knoppen{display:flex;flex-wrap:wrap;gap:12px;margin-top:20px}
.btn{display:inline-flex;align-items:center;min-height:52px;padding:0 26px;border-radius:999px;border:2px solid var(--ink);background:var(--ink);color:#fff;font-weight:600;font-size:17px;text-decoration:none}
.btn:hover{background:#34343C}.btn.ghost{background:none;color:var(--ink)}.btn.ghost:hover{background:var(--ink);color:#fff}
"""
e = html.escape
for bron in sorted((root / 'bouw/themas').glob('*.json')):
    d = json.loads(bron.read_text(encoding='utf-8')); slug = bron.stem; url = f'{B}prompts/{slug}/'
    alinea = lambda t: ''.join(f'<p>{e(x)}</p>' for x in t.split('\n'))
    delen = ''
    for i, p in enumerate(d['prompts'], 1):
        delen += (f'<section><h2>{i}. {e(p["titel"])}</h2>\n{alinea(p["wanneer"])}\n'
            f'<div class="prompt"><p>{e(p["prompt"])}</p><div class="pv"><button class="copy" type="button" data-copy="{e(p["prompt"])}" hidden>Kopieer</button><span class="copied" role="status"></span></div></div>\n'
            f'<h3>Waarom dit werkt</h3>{alinea(p["waarom"])}\n'
            f'<h3>Voorbeeld</h3><div class="kader"><p class="vb">{e(p["voor_label"])}</p>{alinea(p["voor"])}<p class="vb">{e(p["na_label"])}</p>{alinea(p["na"])}</div>\n'
            f'<h3>Pas hem aan</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in p["aanpassen"])}</ul></section>\n')
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': d['h1'], 'description': d['omschrijving'], 'inLanguage': 'nl', 'url': url, 'mainEntityOfPage': url, 'image': B + 'deelbeeld.png',
         'datePublished': d['start'], 'dateModified': d.get('gewijzigd', d['start']), 'author': {'@id': B + '#organisatie'}, 'publisher': {'@type': 'Organization', '@id': B + '#organisatie', 'name': 'Werkwijs', 'url': B, 'logo': B + 'logo-512.png'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Werkwijs', 'item': B}, {'@type': 'ListItem', 'position': 2, 'name': 'Prompts: ' + d['naam'], 'item': url}]}]}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    t = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
{meetblok}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(d['title'])}</title>
<meta name="description" content="{e(d['omschrijving'])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(d['h1'])}">
<meta property="og:description" content="{e(d['omschrijving'])}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Werkwijs">
<meta property="og:locale" content="nl_NL">
<meta property="og:image" content="{B}deelbeeld.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Werkwijs: van losse prompt naar vaste werkwijze">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../logo.png">
<link rel="preload" href="../../fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../../fonts/fonts.css?v=2">
<link rel="stylesheet" href="../../meten.css?v=1">
<style>
{css}</style>
<script type="application/ld+json">{ld}</script>
</head>
<body data-thema="{slug}">
<div class="wrap">
<header class="nav">
<a class="brand" href="../../"><img src="../../logo.png" width="32" height="32" alt="">Werkwijs</a>
<nav class="lang" aria-label="Hoofdmenu"><a href="../../#prompts">Alle prompts</a><a href="../../#blauwdrukken">Blauwdrukken</a><a class="ig" href="https://www.instagram.com/werkwijs" rel="noopener" aria-label="Werkwijs op Instagram" title="Werkwijs op Instagram">@</a></nav>
</header>
<main>
<span class="lbl">Weekthema: {e(d['naam'])}</span>
<h1>{e(d['h1'])}</h1>
<p class="intro">{e(d['intro'])}</p>
{delen}<section><h2>Let op</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in d['letop'])}</ul></section>
<section><h2>Vaker nodig?</h2>{alinea(d['slot'])}
<div class="knoppen"><a class="btn" href="../../#blauwdrukken">Bekijk de blauwdrukken</a><a class="btn ghost" href="../../#prompts">Andere thema's</a></div></section>
</main>
<footer class="foot"><span>Werkwijs · AI-blauwdrukken voor je dagelijks werk</span><nav aria-label="Voet"><a href="../../privacy.html">Privacy</a><a href="../../voorwaarden.html">Voorwaarden</a><a class="iglink" href="https://www.instagram.com/werkwijs" rel="noopener"><span class="ig" aria-hidden="true">@</span>Instagram: @werkwijs</a></nav></footer>
</div>
<script src="../kopieer.js?v=1" defer></script>
<script src="../../meten.js?v=5" data-wortel="../../" defer></script>
</body>
</html>
"""
    (root / 'prompts' / slug).mkdir(parents=True, exist_ok=True)
    (root / 'prompts' / slug / 'index.html').write_text(t, encoding='utf-8'); print(slug, len(t))
