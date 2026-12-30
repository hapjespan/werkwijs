"""Maakt deelbeeld.png (1200 x 630), de deelafbeelding van de homepage, de vaste pagina's en de themapagina's.
Nodig: playwright met Chrome, en Pillow. Na een nieuwe versie het nummer in deelbeeld.png?v= overal ophogen."""
import io, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
W = pathlib.Path(__file__).resolve().parent.parent; F = (W / 'fonts').as_uri()
CSS = f'''@font-face{{font-family:P;font-weight:800;src:url({F}/poppins-latin-800-normal.woff2)}}@font-face{{font-family:I;font-weight:600;src:url({F}/inter-latin-600-normal.woff2)}}@font-face{{font-family:I;font-weight:400;src:url({F}/inter-latin-400-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#F6EDE4;color:#17171C;position:relative}}
.m{{position:absolute;left:72px;top:56px;display:flex;align-items:center;gap:20px;font:800 38px P;letter-spacing:-.03em}}.m img{{width:60px;border-radius:10px}}
h1{{position:absolute;left:72px;top:186px;font:800 88px/1.36 P;letter-spacing:-.04em;white-space:nowrap}}mark{{background:#FE551C;color:#fff;border-radius:10px;padding:0 .16em .02em;margin-left:-.05em}}
.v{{position:absolute;left:72px;right:72px;top:511px;border-top:3px solid #17171C;padding-top:26px;display:flex;justify-content:space-between;font:600 30px I}}.v span+span{{font-weight:400}}'''
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); s = b.new_page(viewport={'width': 1200, 'height': 630})
    t = W / '.deel.html'
    t.write_text(f'<meta charset=utf-8><style>{CSS}</style><div class=m><img src="{(W / "logo-512.png").as_uri()}">Werkwijs</div><h1>AI-prompts voor je werk.<br><mark>Elke week 3, gratis.</mark></h1><div class=v><span>Kopiëren en plakken, zonder account</span><span>werkwijs.app</span></div>')
    s.goto(t.as_uri()); s.wait_for_timeout(200)
    assert s.evaluate('document.querySelector("h1").getBoundingClientRect().right') <= 1128
    Image.open(io.BytesIO(s.screenshot())).convert('RGB').quantize(64, dither=0).save(W / 'deelbeeld.png', optimize=True)
    t.unlink(); b.close()
