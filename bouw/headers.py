"""Maakt bij elke build de beveiligingsheaders voor goStatic.
De codes (hashes) van scripts en stijlen in de pagina's worden hier berekend, dus een wijziging in de HTML vraagt geen handwerk."""
import base64, hashlib, json, pathlib, re, sys
site, doel = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
scripts, stijlen = set(), set()
code = lambda t: "'sha256-" + base64.b64encode(hashlib.sha256(t.encode()).digest()).decode() + "'"
for f in list(site.glob('*.html')) + list(site.glob('en/*.html')) + list(site.glob('prompts/*/index.html')):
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
koppen = {'Content-Security-Policy': csp, 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'strict-origin-when-cross-origin'}
doel.parent.mkdir(parents=True, exist_ok=True)
doel.write_text(json.dumps({'configs': [{'path': '*', 'fileExtension': '*', 'headers': [{'key': k, 'value': v} for k, v in koppen.items()]}]}, indent=1))
print(len(scripts), 'scripts,', len(stijlen), 'stijlen')
