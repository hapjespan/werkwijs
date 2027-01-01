"""Maakt bij elke build de pagina's sneller. De bronbestanden blijven gewoon leesbaar, alleen de gebouwde versie verandert.
- fonts.css, meten.css en kop.css gaan in de pagina zelf, zodat geen stijlbestand het tekenen ophoudt
- de lettertypes boven de vouw worden vooraf geladen; tot die tijd staat er een reserveletter op dezelfde maat, zodat er niets
  verspringt (font-display:optional en lettertypes in de pagina zelf zijn getest en geven in Chrome juist wel verspringing)
- scripts en lettertypes krijgen een versie op basis van hun inhoud, zodat ze een jaar in de cache mogen
- Cloudflare zet geen extra script meer in de pagina om mailadressen te verbergen
Draait voor headers.py, want die berekent de codes van de stijlen en scripts."""
import base64, hashlib, pathlib, re, sys
site = pathlib.Path(sys.argv[1])

# Reserveletters met de maten van Inter en Poppins: (gewicht, 0 = normaal of 1 = vet, daarna de maat per letter uit BRON).
# Maat = breedte van de teksten die dit gewicht op de homepage gebruiken, in het echte lettertype gedeeld door die in de reserveletter.
RESERVE = {
    'Inter': ((.96875, .2412, 0), [('400', 0, 106.68, 107.62, 93.57, 99.99, 101.97), ('500', 0, 107.98, 107.91, 95.56, 101.37, 101.66),
                                    ('600', 1, 101.52, 107.24, 84.54, 99.03, 96.52)]),
    'Poppins': ((1.05, .35, .1), [('700', 1, 106.40, 112.98, 89.89, 103.92, 102.37), ('800', 1, 108.78, 115.20, 90.64, 105.75, 103.19)]),
}
BRON = {'Arial': (("Arial", "ArialMT", "Liberation Sans"), ("Arial Bold", "Arial-BoldMT", "Liberation Sans Bold")),
        'Roboto': (("Roboto", "Roboto-Regular"), ("Roboto Bold", "Roboto-Bold", "Roboto")),
        'DejaVu Sans': (("DejaVu Sans", "DejaVuSans"), ("DejaVu Sans Bold", "DejaVuSans-Bold")),
        'Noto Sans': (("Noto Sans", "NotoSans-Regular"), ("Noto Sans Bold", "NotoSans-Bold", "Noto Sans")),
        'Open Sans': (("Open Sans", "OpenSans-Regular"), ("Open Sans Bold", "OpenSans-Bold", "Open Sans"))}

def reserveletters():
    uit = []
    for naam, ((op, neer, tussen), gewichten) in RESERVE.items():
        for gewicht, vet, *maten in gewichten:
            for (bron, namen), maat in zip(BRON.items(), maten):
                src = ','.join(f'local("{n}")' for n in namen[vet])
                uit.append(f'@font-face{{font-family:"{naam} {bron}";font-weight:{gewicht};src:{src};size-adjust:{maat}%;'
                           f'ascent-override:{op / maat * 1e4:.2f}%;descent-override:{neer / maat * 1e4:.2f}%;line-gap-override:{tussen / maat * 1e4:.2f}%}}')
    return ''.join(uit)

def lees(naam): return (site / naam).read_text(encoding='utf-8')
def compact(css): return re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', css, flags=re.S))
def reeks(css):
    def stapel(m): return ','.join([f'"{m[1]}"'] + [f'"{m[1]} {bron}"' for bron in BRON]) + ',system-ui'
    return re.sub(r'"?\b(Inter|Poppins)"?,system-ui', stapel, css)

def letterlink(naam): return f"/fonts/{naam}?v={hashlib.sha256((site / 'fonts' / naam).read_bytes()).hexdigest()[:10]}"
kaal = compact(lees('fonts/fonts.css'))
letters = re.sub(r'url\(([^)]+)\)', lambda m: f'url({letterlink(m[1])})', kaal)
icoon = 'url(data:image/svg+xml;base64,' + base64.b64encode((site / 'instagram.svg').read_bytes()).decode() + ')'
stijl = '<style>' + letters + reserveletters() + reeks(compact(lees('meten.css') + lees('kop.css'))).replace('url(instagram.svg)', icoon) + '</style>'
def vooraf(*namen): return ''.join(f'<link rel="preload" href="{letterlink(n + "-normal.woff2")}" as="font" type="font/woff2" crossorigin>\n' for n in namen)
VOORAF = vooraf('poppins-latin-800', 'inter-latin-400', 'inter-latin-500', 'inter-latin-600')

def versie(m):
    pad = m[2].split('/')[-1]
    bestand = site / ('prompts/' + pad if pad == 'kopieer.js' else pad)
    return f'{m[1]}{m[2]}?v={hashlib.sha256(bestand.read_bytes()).hexdigest()[:10]}"'

paginas = list(site.glob('*.html')) + list(site.glob('en/*.html')) + list(site.glob('prompts/*/index.html')) + list(site.glob('ai-101/*.html')) + list(site.glob('ai-101/*/index.html')) + list(site.glob('blauwdrukken/*/index.html'))
for f in paginas:
    t = f.read_bytes().decode()
    t = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + reeks(re.sub(r'url\([./]*instagram\.svg\)', lambda _: icoon, m[1])) + '</style>', t, flags=re.S)
    t = re.sub(r'<link rel="preload"[^>]*as="font"[^>]*>\n?', '', t)
    extra = vooraf('poppins-latin-700') if f == site / 'index.html' else ''
    t = re.sub(r'<link rel="stylesheet" href="[./]*fonts/fonts\.css[^>]*>', lambda _: VOORAF + extra + stijl, t)
    t = re.sub(r'\n?<link rel="stylesheet" href="[./]*(?:meten|kop)\.css[^>]*>', '', t)
    t = re.sub(r'(<script src=")([^"?]+\.js)(?:\?v=[^"]*)?"', versie, t)
    t = re.sub(r'(<img src=")[./]*logo\.png"', r'\1/logo-64.webp"', t)
    t = re.sub(r'(<body[^>]*>)', r'\1<!--email_off-->', t, count=1).replace('</body>', '<!--/email_off--></body>')
    if 'rel="stylesheet"' in t: print('LET OP: nog een los stijlbestand in', f)
    f.write_bytes(t.encode())
print(len(paginas), "pagina's versneld")
