"""Maakt de pagina van de blauwdruk Planning. Draai na elke wijziging: python3 bouw/blauwdruk.py
De prompts en het voorbeeld komen letterlijk uit blauwdrukken/planning/blauwdruk-planning.zip, nooit uit dit bestand.
Na het maken worden de vier kopieerteksten en de zichtbare teksten vergeleken met de zip. Met een map erachter ook met die map:
  python3 bouw/blauwdruk.py /pad/naar/blauwdruk-planning
Deelbeeld opnieuw maken: python3 bouw/blauwdruk.py --beeld (nodig: playwright met Chrome, en Pillow)."""
import html, json, pathlib, re, sys, zipfile
from html.parser import HTMLParser
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ai101 import W, SITE, META, CSS, ORG, WEB, esc, inl, blok, quotes, kaal, kop

SLUG, DATUM = 'planning', '2027-01-01'
MAP = W / 'blauwdrukken' / SLUG
URL = f'{SITE}blauwdrukken/{SLUG}/'
BEELD = f'{SITE}blauwdrukken/beeld/{SLUG}.png'
ZIP = f'blauwdruk-{SLUG}.zip'
R = '../../'

def uit_zip(naam):
    with zipfile.ZipFile(MAP / ZIP) as z: return z.read(f'blauwdruk-{SLUG}/{naam}').decode('utf-8')
def blokken(tekst): return re.findall(r'^```\n(.*?)\n```$', tekst, re.S | re.M)
def tabel(tekst, kopje):
    r = [[c.strip() for c in l.strip().strip('|').split('|')] for l in tekst.split(kopje, 1)[1].split('\n## ', 1)[0].splitlines() if l.startswith('|')]
    return ('tabel', r[0], r[2:])

# Volgorde = prompt_nr in de meting. Niet veranderen voor 11 februari 2027.
BRONNEN = ['prompts/ochtendoverzicht.md', 'mijn-context.md', 'prompts/past-dit-erbij.md', 'prompts/dag-afsluiten.md']
NAMEN = ['de hoofdprompt', 'je context', 'de prompt Past dit erbij', 'de prompt Dag afsluiten']
def teksten(lees):
    t = [blokken(lees(b)) for b in BRONNEN]
    assert all(len(x) == 1 for x in t), 'elk bestand hoort precies een blok te hebben'
    return [x[0] for x in t]
T = teksten(uit_zip)
GEPLAKT, DAG, OVERZICHT, MORGEN = blokken(uit_zip('voorbeeld/voor-en-na.md'))

def kaart(i): return (f'<div class="prompt"><p class="pt">{esc(T[i])}</p><div class="pv"><button class="copy" type="button" aria-label="Kopieer {NAMEN[i]}" data-copy="{esc(T[i])}" hidden>Kopieer</button><span class="copied" role="status"></span></div></div>')
def vast(t): return f'<p class="vast">{esc(t)}</p>'
p = lambda t: ('p', t)

TITEL = 'Dagplanning maken met AI: prompt en map | Werkwijs'
H1 = 'Dagplanning maken met AI: je *ochtendoverzicht*'
OMS = 'Zet je agenda en taken om in een dagplanning die past. Met een prompt om te kopiëren, een map om te downloaden en een uitgewerkt voorbeeld.'
ANTWOORD = 'Zet je agenda, je taken en je wachtende mails in een AI-assistent, met minuten en deadlines erbij. De prompt hieronder rekent uit hoeveel tijd er tussen je afspraken zit. Je krijgt een korte lijst van wat vandaag af moet, een volgorde die daarin past en eerlijk erbij wat niet meer lukt.'

SECTIES = [
 ('voorbeeld', 'Hoe ziet zo\'n overzicht eruit?', [
  p('Dit is een bedachte woensdag. Het overzicht is gemaakt door Claude, met de prompts van deze pagina. Jouw assistent kan het anders opschrijven.'),
  f'<details class="meer"><summary>Bekijk wat er geplakt is</summary>{vast(GEPLAKT)}<p>Daaronder de hoofdprompt, met deze dag:</p>{vast(DAG)}</details>',
  vast(OVERZICHT),
  p('Er is 270 minuten vrij. Daarvan is 240 gepland en 30 leeg, als speling. Er blijft 75 minuten liggen. Bij VANDAAG stond dat de dag om 17.00 uur stopt, maar volgens de context is dat op woensdag 15.30 uur. Dat zag de assistent zelf.')]),
 ('waarom', 'Waarom werkt deze prompt?', [
  ('ul', ['**Hij kijkt naar je agenda.** Een takenlijst weet niet dat er drie overleggen in je dag zitten. Deze prompt vult alleen de gaten ertussen.',
          '**Hij vraagt voordat hij plant.** Mist er een duur of een deadline, dan vraagt de prompt om eerst vragen te stellen. In een test met slordige invoer kwamen er acht vragen in één bericht, en nog geen planning.',
          '**Hij gaat door tot je tijd op is.** Een eerdere versie liet in een test 120 minuten leeg, terwijl er nog werk lag. Daarom staat dat er nu letterlijk in. In Gemini ging het daarna toch nog mis, zie [Hoe is deze blauwdruk getest?](#getest)',
          '**Hij zegt wat niet past.** Dan kun je dat om negen uur al melden, en niet pas om vijf uur.'])]),
 ('map', 'Wat zit er in de map?', [
  p('De hoofdprompt werkt ook los. Met de map maak je er een vaste gewoonte van: je legt je werkdagen en je grenzen vast, en je hebt ook iets voor halverwege en voor het einde van de dag.'),
  ('tabel', ['Bestand', 'Waarvoor'], [
    ['LEESWIJZER.md', 'Hoe je begint, en wat je doet als het misgaat'],
    ['mijn-context.md', 'Je werkdagen, vaste blokken en grenzen. Eén keer invullen'],
    ['prompts/ochtendoverzicht.md', 'De hoofdprompt, voor het begin van je dag'],
    ['prompts/past-dit-erbij.md', 'Voor een verzoek dat er overdag bij komt'],
    ['prompts/dag-afsluiten.md', 'Maakt de lijst die je morgenochtend plakt'],
    ['voorbeeld/voor-en-na.md', 'De dag van hierboven, van briefje tot overzicht']]),
  f'<div class="knoppen"><a class="btn" href="{ZIP}">Download de map</a></div>',
  '<p class="klein">Een zip met tekstbestanden. Je hoeft je niet aan te melden. Op je telefoon kopieer je de teksten hieronder.</p>',
  f'<p class="klein"><a href="mailto:?subject={html.escape("Blauwdruk%20Planning%20van%20Werkwijs")}&amp;body=https%3A%2F%2Fwerkwijs.app%2Fblauwdrukken%2Fplanning%2F%3Fref%3Dmail-zelf-blauwdruk-planning">Liever op je computer? Mail de link naar jezelf.</a></p>',
  p('De bestanden eindigen op .md. Dat is gewone tekst. Je opent ze met Kladblok of Teksteditor. Meer daarover lees je in [Wat is een MD-bestand?](../../ai-101/md-bestanden/)')]),
 ('context', 'Hoe pas je hem aan op jouw werk?', [
  p('Vul dit blok één keer in en bewaar het in een notitie. Zet het elke ochtend boven de hoofdprompt. Weet je iets niet, laat het dan leeg.'),
  1,
  tabel(uit_zip('mijn-context.md'), '## Wat vul je in'),
  p('Je begintijd, eindtijd en pauze staan in de hoofdprompt zelf, achter VANDAAG. Pas die ook één keer aan.')]),
 ('past-dit-erbij', 'Wat als er overdag iets bij komt?', [
  p('Zeg nog geen ja. Plak eerst deze prompt in hetzelfde gesprek. Je ziet of het past, wat er anders moet wijken en je krijgt een voorzet voor je antwoord.'),
  2,
  p('Kies eerst zelf en verstuur daarna pas je antwoord. De prompt “Weer ja gezegd?” uit het [thema Planning](../../#thema-planning) lijkt hierop, maar kijkt naar je hele week. Deze gaat alleen over vandaag.')]),
 ('dag-afsluiten', 'Hoe neem je mee wat bleef liggen?', [
  p('Sluit je dag af met deze prompt. Je krijgt een lijst die je morgenochtend achter ACTIES plakt.'),
  3,
  p('Na de voorbeelddag van hierboven kwam er dit uit. Er was één taak bij gekomen: cijfers controleren.'),
  vast(MORGEN)]),
 ('privacy', 'Mag je werkagenda in een AI-chatbot?', [
  p('Alleen als je werk dat goedvindt, en dan nog zonder gegevens van anderen. De Autoriteit Persoonsgegevens rekent het als datalek wanneer je persoonsgegevens invoert terwijl dat tegen de afspraken op je werk is. Typ je afspraken daarom zelf over, in een paar woorden.'),
  tabel(uit_zip('LEESWIJZER.md'), '## Wat zet je er niet in'),
  p('Een naam weglaten is niet altijd genoeg. Aan een functie kun je soms ook zien om wie het gaat. Meer voorbeelden staan in [Klantgegevens in AI-chats](../../ai-101/klantgegevens-in-ai-chats/)')]),
 ('werkt-niet', 'Waar werkt het niet voor?', [
  ('ul', ['**Het gaat niet vanzelf.** Je vult elke ochtend zelf je dag in.',
          '**Je schatting blijft een schatting.** Zeg je 30 minuten en duurt het een uur, dan klopt de rest van je dag niet meer.',
          '**Een assistent kan zich verrekenen.** Loop de vrije minuten even na. Klopt het niet, stuur dan: “Reken elk gat opnieuw uit, met begintijd en eindtijd.”',
          '**Hij kiest niet voor je.** Moeten er twee dingen vandaag af en past er één, dan beslis jij welke, of je laat nu al weten dat het later wordt.'])]),
 ('getest', 'Hoe is deze blauwdruk getest?', [
  p('Deze blauwdruk is gemaakt met hulp van AI en getest met Claude. Alle dagen waren bedacht. Deze tests waren losse gesprekken. De hoofdprompt kreeg een gewone dag, een overvolle dag en slordige invoer. Bij de eerste twee klopten de sommen, bij de derde kwamen er eerst vragen. De prompts voor een nieuw verzoek en voor het einde van de dag kregen allebei de voorbeelddag, en ook dat ging goed. Elke test is één keer gedaan, dus een volgende keer kan het anders uitpakken.'),
  p('Op 31 december 2026 is de hoofdprompt ook getest in ChatGPT en Gemini, met een bedachte dag. ChatGPT rekende goed en vulde de hele dag. Bij een tweede dag, waar gegevens ontbraken, stelde ChatGPT eerst vragen. Naar twee deadlines vroeg het niet. Gemini kreeg die tweede dag niet.'),
  p('**In Gemini ging het mis.** De vrije minuten klopten, maar twee uur bleef leeg en drie taken stonden nergens meer. Kijk dus altijd of al je taken terugkomen. Mist er een, stuur dan: “Niet al mijn taken staan erin. Vul de lege gaten, maar laat mijn speling vrij. Zet de rest bij punt 4.” Of dat genoeg helpt, is nog niet getest.'),
  p('In Copilot en op een echte werkdag is hij nog niet getest. De andere twee prompts zijn alleen in Claude getest.')]),
]
FAQ = [
 ('Hoe krijg ik mijn agenda in een AI-assistent?', 'Typ je afspraken over: begintijd, eindtijd en één woord. Dat kan op elk apparaat. In Google Agenda kun je op de computer ook een dag afdrukken en als pdf opslaan. Klassieke Outlook kan je agenda ook afdrukken, maar in de stijl met details komt de tekst van uitnodigingen mee. Daar staan vaak namen in.'),
 ('Moet ik elke ochtend alles opnieuw plakken?', 'Je dag wel, want die is elke ochtend anders. Bewaar je context en de hoofdprompt samen in één notitie, dan vul je alleen de laatste vier regels in. Gebruik je Claude, dan kun je de context in de instructies van een project zetten. Dat kan ook met een gratis account.'),
 ('Wat doe ik eerst als alles vandaag af moet?', 'De prompt noemt hooguit drie dingen en zegt erbij dat het er meer zijn. Welke drie dat worden, stuur je met de regel “Gaat voor” in je context. Bijvoorbeeld: eerst klanten, dan collega’s, dan eigen werk.'),
 ('Hoeveel tijd kost de eerste keer?', 'Reken op ongeveer 10 minuten, waarvan 5 voor je context. Dat is een schatting, geen gemeten tijd.'),
]
BRON = [('Autoriteit Persoonsgegevens: chatbots en datalekken (Engels)', 'https://www.autoriteitpersoonsgegevens.nl/en/current/caution-use-of-ai-chatbot-may-lead-to-data-breaches'),
        ('De tekst van de AVG op EUR-Lex', 'https://eur-lex.europa.eu/eli/reg/2016/679/oj'),
        ('Google Agenda Help: je agenda afdrukken', 'https://support.google.com/calendar/answer/41067?hl=nl-NL'),
        ('Microsoft Support: een agenda afdrukken in Outlook', 'https://support.microsoft.com/topic/ad03c408-1607-4a24-8b35-2c9f46930760'),
        ('Claude Help: wat zijn projecten? (Engels)', 'https://support.claude.com/en/articles/9517075-what-are-projects.md')]

EXTRA = '''
/* Ruimere regels: anders dekt het oranje vlak de staart van de j op de regel erboven af */
h1{line-height:1.38}
h1 mark{white-space:normal}
.pt,.vast{white-space:pre-wrap;overflow-wrap:anywhere}
.pt{font-size:17px;line-height:1.5}
.tekst .vast,.vast{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px 24px;margin-top:20px;font-size:16px;line-height:1.5}
.start{border-top:1px solid var(--line);padding:48px 0 56px;display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:32px 56px;align-items:start}
.start p,.start ul{margin-top:16px}
.start .prompt p{margin-top:0}
.start ul{padding-left:22px}
.start li{margin-top:10px}
.meer{margin-top:20px;border-bottom:1px solid var(--line);padding-bottom:16px}
.meer summary{cursor:pointer;font-weight:600;padding:10px 0}
th,td{overflow-wrap:break-word}
.foot,h1{overflow-wrap:anywhere}
@media (max-width:359px){h1{font-size:30px}}
/* Op een telefoon staat de prompt zo snel mogelijk in beeld; het hele voorbeeld volgt verderop */
@media (max-width:960px){.hero .reel{display:none}.start{grid-template-columns:minmax(0,1fr);padding:32px 0 40px}}
@media (max-width:640px){.pt{font-size:16px}.tekst .vast,.vast{padding:18px}.prompt{padding:20px 18px 16px}}
'''.strip()

def zet(b): return kaart(b) if isinstance(b, int) else b if isinstance(b, str) else blok(b)
def ld():
    beeld = {'@type': 'ImageObject', 'url': BEELD, 'width': 1200, 'height': 630}
    data = {'datePublished': DATUM, 'dateModified': DATUM}
    kruim = [('Werkwijs', SITE), ('Blauwdrukken', SITE + '#blauwdrukken'), ('Planning', URL)]
    g = [ORG, WEB,
      {'@type': 'WebPage', '@id': URL + '#pagina', 'url': URL, 'name': TITEL, 'description': OMS, 'inLanguage': 'nl', 'isPartOf': {'@id': WEB['@id']}, 'breadcrumb': {'@id': URL + '#kruimel'}, 'primaryImageOfPage': beeld, **data, 'speakable': {'@type': 'SpeakableSpecification', 'cssSelector': ['h1', '.antwoord']}, 'mainEntity': {'@id': URL + '#artikel'}},
      {'@type': 'BreadcrumbList', '@id': URL + '#kruimel', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': a} for i, (n, a) in enumerate(kruim, 1)]},
      {'@type': 'Article', '@id': URL + '#artikel', 'headline': kaal(H1), 'description': OMS, 'abstract': quotes(ANTWOORD), 'image': beeld, 'inLanguage': 'nl', **data, 'author': {'@id': ORG['@id']}, 'publisher': {'@id': ORG['@id']}, 'mainEntityOfPage': {'@id': URL + '#pagina'}, 'articleSection': 'Blauwdrukken', 'associatedMedia': {'@type': 'MediaObject', 'name': 'Blauwdruk Planning', 'contentUrl': URL + ZIP, 'encodingFormat': 'application/zip'}, 'citation': [{'@type': 'WebPage', 'name': n, 'url': a} for n, a in BRON]},
      {'@type': 'FAQPage', '@id': URL + '#vragen', 'isPartOf': {'@id': URL + '#pagina'}, 'inLanguage': 'nl', 'mainEntity': [{'@type': 'Question', 'name': quotes(v), 'acceptedAnswer': {'@type': 'Answer', 'text': quotes(a)}} for v, a in FAQ]}]
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

START = f'''<section class="start" id="start"><div><h2>Welke prompt maakt je dagplanning?</h2>
<p><strong>Laat namen, klantgegevens en alles over gezondheid weg.</strong> “Bezet” is genoeg. <a href="#privacy">Mag het van je werk?</a></p>
<p>Kopieer deze prompt en plak je agenda van vandaag eronder.</p>
{kaart(0)}</div>
<div><h2>Wat vul je in?</h2>
{blok(('ul', ['**VANDAAG:** de dag. Pas je werktijden en je pauze één keer aan.', '**AGENDA:** begintijd, eindtijd en één woord. Bijvoorbeeld: 9.30-10.00 teamoverleg.', '**ACTIES:** taak, minuten, deadline. Bijvoorbeeld: offerte afmaken, 90 min, vandaag.', '**MAILS:** per mail één eigen regel. Plak nooit de mail zelf. Bijvoorbeeld: klant wacht op antwoord, 10 min, vandaag.']))}
{blok(p('Is er niets, schrijf dan “geen”. Gebruik hem aan het begin van je werkdag, voordat je mail gaat beantwoorden. Krijg je vragen terug, beantwoord ze dan in één keer.'))}
{blok(p('Kijk daarna of al je taken terugkomen. In Gemini ging dat in een test mis.'))}</div></section>'''
def pagina():
    toc = [(a, k) for a, k, _ in SECTIES] + [('vragen', 'Veelgestelde vragen')]
    lijf = '\n'.join(f'<section id="{a}"><h2>{inl(k)}</h2>\n' + '\n'.join(zet(b) for b in bb) + '</section>' for a, k, bb in SECTIES)
    faq = ''.join(f'<details><summary><h3>{inl(v)}</h3></summary><p>{inl(a)}</p></details>' for v, a in FAQ)
    bron = ''.join(f'<li><a href="{esc(a)}" rel="noopener">{inl(n)}</a></li>' for n, a in BRON)
    k1 = esc(kaal(H1))
    return f'''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
{META}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(TITEL)}</title>
<meta name="description" content="{esc(OMS)}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="canonical" href="{URL}">
<meta property="og:title" content="{k1}">
<meta property="og:description" content="{esc(OMS)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{URL}">
<meta property="og:site_name" content="Werkwijs">
<meta property="og:locale" content="nl_NL">
<meta property="og:image" content="{BEELD}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Eerst zien wat er past. Blauwdruk Planning van Werkwijs">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F6EDE4">
<link rel="icon" type="image/png" sizes="192x192" href="{R}favicon.png">
<link rel="apple-touch-icon" href="{R}apple-touch-icon.png">
<link rel="stylesheet" href="{R}fonts/fonts.css?v=2">
<link rel="stylesheet" href="{R}meten.css?v=1">
<style>
{CSS.replace("@@", R)}
{EXTRA}
</style>
<script type="application/ld+json">{ld()}</script>
</head>
<body data-thema="blauwdruk-{SLUG}">
<a class="skip" href="#inhoud">Naar de inhoud</a>
<div class="wrap">
<header class="nav">
<a class="brand" href="{R}"><img src="{R}logo.png" width="32" height="32" alt="">Werkwijs</a>
<nav class="navlinks" aria-label="Hoofdmenu"><a href="{R}ai-101/">AI 101</a><a href="{R}#prompts">Prompts</a><a href="{R}#blauwdrukken">Blauwdrukken</a></nav><a class="ig" href="https://www.instagram.com/werkwijs" rel="noopener" aria-label="Werkwijs op Instagram"><span class="igi"></span></a>
</header>
<nav class="kruim" aria-label="Kruimelpad"><ol><li><a href="{R}">Werkwijs</a></li><li><a href="{R}#blauwdrukken">Blauwdrukken</a></li><li aria-current="page">Planning</li></ol></nav>
<main id="inhoud">
<div class="hero"><div><span class="lbl">Blauwdruk Planning</span><h1>{kop(H1)}</h1><p class="antwoord">{inl(ANTWOORD)}</p></div><aside class="reel" aria-label="Voorbeeld"><span class="lbl">Voorbeeld van een woensdag</span><p class="rk">Eerst zien wat er <mark>past.</mark></p><dl><div><dt>Vandaag af</dt><dd>Mail, offerte, notulen</dd></div><div><dt>Vrije tijd</dt><dd>270 minuten</dd></div><div><dt>Speling</dt><dd>30 minuten</dd></div><div><dt>Past niet</dt><dd>75 minuten</dd></div></dl></aside></div>
{START}
<div class="les"><nav class="toc" aria-label="Op deze pagina"><span class="lbl">Op deze pagina</span><ul>{''.join(f'<li><a href="#{a}">{inl(k)}</a></li>' for a, k in toc)}</ul></nav>
<article class="tekst">
{lijf}
<section id="vragen"><h2>Veelgestelde vragen</h2><div class="faq">{faq}</div></section>
<section id="bronnen"><h2>Bronnen</h2><ul class="bron">{bron}</ul><p class="klein">Dit is algemene uitleg en geen juridisch advies. Zie je een fout? Mail <a href="mailto:info@boxme.nl?subject=Blauwdruk%20Planning">info@boxme.nl</a>.</p></section>
</article></div>
<section class="band" id="volg"><span class="lbl">Hierna</span><h2>De andere vijf blauwdrukken zijn in de maak.</h2><p>Op Instagram hoor je als eerste wanneer er een klaar is.</p><div class="knoppen"><a class="btn" href="https://www.instagram.com/werkwijs" rel="noopener" data-ww-cta="blauwdruk">Volg @werkwijs</a></div></section>
</main>
<footer class="foot"><span>Werkwijs · AI-prompts voor je werk</span><nav aria-label="Voet"><a href="{R}privacy.html">Privacy</a><a href="{R}voorwaarden.html">Voorwaarden</a><a href="{R}privacy.html#cookies">Cookies en AVG</a><a class="iglink" href="https://www.instagram.com/werkwijs" rel="noopener"><span class="igi" aria-hidden="true"></span>Instagram: @werkwijs</a></nav></footer>
</div>
<script src="{R}prompts/kopieer.js?v=1" defer></script>
<script src="{R}meten.js?v=7" data-wortel="{R}" defer></script>
</body>
</html>
'''

class Lezer(HTMLParser):
    def __init__(s): super().__init__(); s.kopie, s.zicht, s.vast, s.nu = [], [], [], None
    def handle_starttag(s, tag, a):
        a = dict(a)
        if 'data-copy' in a: s.kopie.append(a['data-copy'])
        if tag == 'p' and a.get('class') in ('pt', 'vast'): s.nu = s.zicht if a['class'] == 'pt' else s.vast; s.nu.append('')
    def handle_endtag(s, tag):
        if tag == 'p': s.nu = None
    def handle_data(s, d):
        if s.nu is not None: s.nu[-1] += d
def controle(bestand, extra=None):
    l = Lezer(); l.feed(bestand.read_text(encoding='utf-8'))
    bronnen = [('zip', uit_zip)] + ([(extra, lambda n: (pathlib.Path(extra) / n).read_text(encoding='utf-8'))] if extra else [])
    for naam, lees in bronnen:
        t = teksten(lees)
        assert l.kopie == t, f'kopieertekst wijkt af van {naam}'
        assert l.zicht == t, f'zichtbare tekst wijkt af van {naam}'
        assert l.vast == blokken(lees('voorbeeld/voor-en-na.md')), f'voorbeeld wijkt af van {naam}'
        print('gelijk:', len(t), 'prompts en', len(l.vast), 'voorbeeldblokken met', naam)

def beeld():
    import io
    from PIL import Image
    from playwright.sync_api import sync_playwright
    F = (W / 'fonts').as_uri(); t = W / '.deel.html'
    css = f'''@font-face{{font-family:P;font-weight:800;src:url({F}/poppins-latin-800-normal.woff2)}}@font-face{{font-family:I;font-weight:600;src:url({F}/inter-latin-600-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#F6EDE4;color:#17171C;font-family:I;font-weight:600;padding:64px 72px;display:flex;flex-direction:column;border-top:12px solid #FE551C}}
.m{{display:flex;align-items:center;gap:16px;font-size:30px}}.m img{{width:52px;border-radius:10px}}.l{{margin-top:auto;font-size:26px;letter-spacing:.08em;text-transform:uppercase;color:#B53A0B}}
h1{{font:800 100px/1.2 P;letter-spacing:-.035em;margin:18px 0 auto;text-wrap:balance}}mark{{background:#FE551C;color:#fff;border-radius:10px;padding:0 .14em;line-height:1}}.v{{font-size:26px;color:#55555C}}'''
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); s = b.new_page(viewport={'width': 1200, 'height': 630})
        t.write_text(f'<meta charset=utf-8><style>{css}</style><div class=m><img src="{(W / "logo-512.png").as_uri()}">@werkwijs</div><div class=l>Blauwdruk Planning</div><h1>Eerst zien wat er <mark>past.</mark></h1><div class=v>werkwijs.app/blauwdrukken/planning</div>')
        s.goto(t.as_uri()); s.wait_for_timeout(200)
        doel = W / 'blauwdrukken/beeld'; doel.mkdir(exist_ok=True)
        Image.open(io.BytesIO(s.screenshot())).convert('RGB').quantize(64, dither=0).save(doel / f'{SLUG}.png', optimize=True)
        b.close()
    t.unlink()

if __name__ == '__main__':
    if '--beeld' in sys.argv: beeld()
    assert len(TITEL) <= 60 and len(OMS) <= 155 and 40 <= len(ANTWOORD.split()) <= 60, (len(TITEL), len(OMS), len(ANTWOORD.split()))
    (MAP / 'index.html').write_text(pagina(), encoding='utf-8')
    controle(MAP / 'index.html', next((a for a in sys.argv[1:] if not a.startswith('--')), None))
