"""Maakt bij elke build de beveiligingsheaders voor goStatic.
De codes (hashes) van scripts en stijlen in de pagina's worden hier berekend, dus een wijziging in de HTML vraagt geen handwerk."""
import base64, hashlib, json, pathlib, re, sys
# bron = de pagina's van voor snelheid.py. Hun codes blijven geldig, voor themapagina's die Cloudflare nog met de vorige versie van het sjabloon bewaart.
site, doel, bron = (pathlib.Path(p) for p in sys.argv[1:4])
scripts, stijlen = set(), set()
code = lambda t: "'sha256-" + base64.b64encode(hashlib.sha256(t.encode()).digest()).decode() + "'"
for f in [f for map in (site, bron) for deel in ('*.html', 'en/*.html', 'prompts/*/index.html', 'ai-101/*.html', 'ai-101/*/index.html', 'blauwdrukken/*/index.html') for f in map.glob(deel)]:
    t = f.read_bytes().decode()
    for attr, inhoud in re.findall(r'<script([^>]*)>(.*?)</script>', t, re.S):
        if 'src=' not in attr and 'ld+json' not in attr: scripts.add(code(inhoud))
    for inhoud in re.findall(r'<style[^>]*>(.*?)</style>', t, re.S): stijlen.add(code(inhoud))
assert scripts and stijlen
ga = 'https://www.googletagmanager.com https://*.google-analytics.com https://*.analytics.google.com'
csp = '; '.join([
    "default-src 'none'",
    "script-src 'self' https://www.googletagmanager.com " + ' '.join(sorted(scripts)),
    "style-src 'self' " + ' '.join(sorted(stijlen)),
    "img-src 'self' data: " + ga, "font-src 'self'", "connect-src 'self' " + ga,
    "manifest-src 'self'", "worker-src 'self'", "media-src 'self'",
    "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'"])
koppen = {'Content-Security-Policy': csp, 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'strict-origin-when-cross-origin',
    # Wat de site niet gebruikt staat uit. Kopieren naar het klembord blijft aan voor de eigen site: de kopieerknoppen hebben dat nodig.
    'Permissions-Policy': ', '.join([f'{x}=()' for x in ('accelerometer', 'camera', 'display-capture', 'geolocation', 'gyroscope',
        'magnetometer', 'microphone', 'midi', 'payment', 'serial', 'usb', 'xr-spatial-tracking')] + ['clipboard-write=(self)'])}
doel.parent.mkdir(parents=True, exist_ok=True)
regel = lambda pad, soort, koppen: {'path': pad, 'fileExtension': soort, 'headers': [{'key': k, 'value': v} for k, v in koppen.items()]}
# Cache: lettertypes en scripts met een versie in de link een jaar, beelden een maand. Pagina's en sw.js staan hier bewust niet bij, die blijven vers.
JAAR = {'Cache-Control': 'public, max-age=31536000, immutable'}
MAAND = {'Cache-Control': 'public, max-age=2592000'}
regels = [regel('*', '*', koppen), regel('/fonts/', 'woff2', JAAR)]
regels += [regel(pad, 'js', JAAR) for pad in ('/meten.js', '/seintje.js', '/prompts/kopieer.js')]
regels += [regel('*', soort, MAAND) for soort in ('png', 'webp', 'svg')]
doel.write_text(json.dumps({'configs': regels}, indent=1))
print(len(scripts), 'scripts,', len(stijlen), 'stijlen')
