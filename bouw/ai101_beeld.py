"""Maakt per les van AI 101 een deelbeeld (1200 x 630) in de stijl van de reels. Nodig: playwright met Chrome, en Pillow."""
import io, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ai101 import W, P, HUB, N, kop, inl
from PIL import Image
from playwright.sync_api import sync_playwright
F = (W / 'fonts').as_uri()
CSS = f'''@font-face{{font-family:P;font-weight:800;src:url({F}/poppins-latin-800-normal.woff2)}}@font-face{{font-family:I;font-weight:600;src:url({F}/inter-latin-600-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#F6EDE4;color:#17171C;font-family:I;font-weight:600;padding:64px 72px;display:flex;flex-direction:column;border-top:12px solid #D9CEC2;position:relative}}
i{{position:absolute;left:0;top:-12px;height:12px;background:#FE551C}}.m{{display:flex;align-items:center;gap:16px;font-size:30px}}.m img{{width:52px;border-radius:10px}}.l{{margin-top:auto;font-size:26px;letter-spacing:.08em;text-transform:uppercase;color:#B53A0B}}
h1{{font:800 82px/1.2 P;letter-spacing:-.035em;margin:18px 0 auto;text-wrap:balance;max-width:1050px}}mark{{background:#FE551C;color:#fff;border-radius:10px;padding:0 .14em;line-height:1;-webkit-box-decoration-break:clone}}b{{font-weight:inherit;white-space:nowrap}}.v{{font-size:26px;color:#55555C}}'''
heel = lambda t: re.sub(r'\w+-\w+', lambda m: '<b>' + m[0] + '</b>', t)   # een woord met een streepje breekt niet af over twee regels
uit = W / 'ai-101/beeld'; uit.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); s = b.new_page(viewport={'width': 1200, 'height': 630})
    for nr, x in [(0, HUB)] + list(enumerate(P, 1)):
        t = W / '.deel.html'
        t.write_text(f'<meta charset=utf-8><style>{CSS}</style><i style="width:{100 * (nr or N) / N}%"></i><div class=m><img src="{(W / "logo-512.png").as_uri()}">@werkwijs</div><div class=l>{"AI 101 · Les %d van %d" % (nr, N) if nr else "AI 101 · Gratis · %d lessen" % N}</div><h1>{heel(kop(x["h1"]))}</h1><div class=v>werkwijs.app/ai-101</div>')
        s.goto(t.as_uri()); s.wait_for_timeout(80)
        assert s.evaluate('document.body.scrollHeight') <= 630, x['slug']
        Image.open(io.BytesIO(s.screenshot())).convert('RGB').quantize(64, dither=0).save(uit / f'{x["slug"] or "ai-101"}.png', optimize=True)
    t.unlink(); b.close()
