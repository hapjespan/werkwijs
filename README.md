# Werkwijs meldingen

Cloudflare Worker op `werkwijs.app/push/*`. Bewaart aanmeldingen voor meldingen en stuurt op werkdagen om 7:30 (Nederlandse tijd) een seintje dat de nieuwe post van @werkwijs online staat.

- `GET /push/sleutel`: publieke sleutel voor het aanmelden in de browser.
- `POST /push/aan`: aanmelding opslaan (stuurt een welkomstmelding).
- `POST /push/uit`: aanmelding verwijderen.
- `GET /push/stand`: aantal aanmeldingen.

Opslag: KV-namespace `werkwijs-meldingen` (binding `PUSH`). De VAPID-sleutels maakt de Worker zelf aan bij het eerste gebruik en bewaart ze in KV; er staan geen geheimen in deze code.

De teksten en het weekritme staan in `src/index.js` (`THEMAS` en `meldingVan`). Uitrollen: de code van `src/index.js` in Cloudflare plakken (Workers, werkwijs-meldingen, Edit code) en op Deploy klikken. Er is bewust geen koppeling tussen Cloudflare en GitHub.

## Themapagina's

De inhoud staat niet in deze openbare repo maar in KV, onder de sleutel `themas` (JSON). Elk thema heeft een `start`; tot die datum geeft de Worker een 404 en ontbreekt het in de sitemap en `llms.txt`. De vorm staat in `prompts/sjabloon/index.html` op de tak `gh-pages`.

De Worker vult in het sjabloon ook in:

- `{{sprong}}`: sprongetjes naar de prompts, met per prompt het veld `kort` uit KV (zonder `kort` de titel).
- `{{volgende}}`: kop en zin over het eerstvolgende thema uit `THEMAS`, gerekend vanaf vandaag. Na het laatste thema staat er een vaste zin.
- `{{blauwdruk}}`: de tekst van `slot` als een regel, voor de link naar de blauwdrukken.
- `{{letop}}`: achter de eerste zin met "persoonsgegevens" komt een link naar `/ai-101/klantgegevens-in-ai-chats/`.

Volgorde bij uitrollen: eerst deze Worker, dan de site. De Worker werkt ook met het oude sjabloon; het nieuwe sjabloon werkt niet met de oude Worker.

Testen: `node test/sitemap.mjs` en `node test/pagina.mjs`.
