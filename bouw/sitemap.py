"""Maakt bij elke build de sitemap uit de pagina's die er echt staan.
Een nieuwe pagina komt er vanzelf in; pagina's met noindex niet. Een datum in sitemap.xml blijft staan,
een nieuwe pagina zonder datum krijgt de datum van de build. Themapagina's voegt de Worker toe."""
import datetime, pathlib, re, sys
SITE = 'https://werkwijs.app/'
site = pathlib.Path(sys.argv[1]); doel = site / 'sitemap.xml'
oud = re.findall(r'<loc>(.*?)</loc><lastmod>(.*?)</lastmod>', doel.read_text())
volgorde = [u for u, _ in oud]; datums = dict(oud); vandaag = datetime.date.today().isoformat()
paden = {}
for f in site.rglob('*.html'):
    pad = f.relative_to(site).as_posix()
    if re.match(r'(bouw|maand[^/]*|start|prompts)/', pad): continue
    if re.search(r'<meta name="robots" content="[^"]*noindex', f.read_text()): continue
    url = SITE + re.sub(r'(^|/)index\.html$', r'\1', pad)
    paden[url] = datums.get(url, vandaag)
assert SITE in paden
urls = sorted(paden, key=lambda u: (volgorde.index(u) if u in volgorde else len(volgorde), u))
doel.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{u}</loc><lastmod>{paden[u]}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print(len(urls), 'paginas in de sitemap')
