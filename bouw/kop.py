"""Zet op elke pagina van de site dezelfde kop. Dit is de enige plek voor de HTML van de kop; de opmaak staat in kop.css.
Draait vanzelf bij elke uitrol (Dockerfile) en aan het eind van ai101.py. Een nieuwe pagina krijgt de kop dus ook als hij er
geen of een andere heeft. Met de hand: python3 bouw/kop.py. Alleen controleren: python3 bouw/kop.py . --controle"""
import pathlib, re, sys

OVERSLAAN = {'.git', 'start', 'bouw'}   # geen pagina's van de site; mappen die met maand beginnen ook niet
CSS = 'kop.css?v=1'

def maak(pad):
    """pad = het bestand vanaf de hoofdmap, bijvoorbeeld ai-101/wat-is-ai/index.html"""
    thuis = pad == 'index.html'
    r = '/' if pad == '404.html' else '../' * pad.count('/') or ('' if thuis else './')   # de 404-pagina verschijnt op elk adres
    start, naam = ('#top', 'Werkwijs, naar boven') if thuis else (r, 'Werkwijs, naar de homepage')
    hub = pad == 'ai-101/index.html'
    taal = ' lang="nl"' if pad.startswith('en/') else ''
    return f'''<header class="kop"{taal}><div class="kopbin"><div class="koprij">
<a class="brand" href="{start}" aria-label="{naam}"><img src="{r}logo.png" width="32" height="32" alt="">Werkwijs</a>
<nav class="navlinks" aria-label="Hoofdmenu"><a href="{'./' if hub else r + 'ai-101/'}"{' aria-current="page"' if hub else ''}>AI 101</a><a href="{r}#prompts">Prompts</a><a href="{r}#blauwdrukken">Blauwdrukken</a></nav>
<a class="ig" href="https://www.instagram.com/werkwijs" rel="noopener" aria-label="Werkwijs op Instagram" title="Werkwijs op Instagram"><span class="igi"></span></a>
</div></div></header>
''', f'<link rel="stylesheet" href="{r}{CSS}">\n'

def zet(t, pad):
    kop, link = maak(pad)
    assert '</head>' in t and re.search(r'<body[^>]*>', t), f'{pad}: geen gewone pagina, de kop past er niet in'
    t = re.sub(r'<link rel="stylesheet" href="[./]*kop\.css[^>]*>\n?', '', t)
    i = t.find('<style>') if 0 <= t.find('<style>') < t.index('</head>') else t.index('</head>')
    t = t[:i] + link + t[i:]
    # De kop van de pagina staat altijd voor <main>; een <header> in de tekst zelf blijft dus staan.
    b = re.search(r'<body[^>]*>\n?', t).end(); m = t.find('<main', b); m = m if m >= 0 else len(t)
    voor = re.sub(r'<header\b.*?</header>\n?', '', t[b:m], flags=re.S)
    s = re.match(r'(?:\s|<!--.*?-->)*<a class="skip".*?</a>\n?', voor, re.S); s = s.end() if s else 0
    return t[:b] + voor[:s] + kop + voor[s:] + t[m:]

def alles(site, controle=False):
    site = pathlib.Path(site); anders = []; n = 0
    for f in sorted(site.rglob('*.html')):
        pad = f.relative_to(site).as_posix(); map_ = pad.split('/')[0]
        if map_ in OVERSLAAN or map_.startswith('maand'): continue
        t = f.read_bytes().decode()
        if 'http-equiv="refresh"' in t: continue   # stuurt alleen door
        n += 1; nieuw = zet(t, pad)
        if nieuw != t:
            anders.append(pad)
            if not controle: f.write_bytes(nieuw.encode())
    print(n, "pagina's met dezelfde kop;", ('wijkt af: ' if controle else 'aangepast: ') + ', '.join(anders) if anders else 'alles was al gelijk')
    return anders

if __name__ == '__main__':
    arg = [a for a in sys.argv[1:] if a != '--controle']
    anders = alles(arg[0] if arg else pathlib.Path(__file__).resolve().parent.parent, '--controle' in sys.argv)
    if '--controle' in sys.argv and anders: sys.exit(1)
