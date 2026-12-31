// Werkwijs meldingen: bewaart aanmeldingen en stuurt elke werkdag om 7:30 (Nederlandse tijd)
// een melding dat de nieuwe post online staat. Draait als Cloudflare Worker op werkwijs.app/push/*.
// Bouwt daarnaast de themapagina's uit de database en geeft ze pas vrij vanaf de maandag van het thema.
// Opslag: KV-namespace met binding PUSH. De VAPID-sleutels maakt de Worker zelf aan en bewaart ze in KV.

const SITE = 'https://werkwijs.app';
const INSTAGRAM = 'https://www.instagram.com/werkwijs/';
const CONTACT = 'mailto:info@boxme.nl';
const PER_RONDE = 20;        // meldingen per run; blijft binnen de grenzen van het gratis plan
const EERSTE_MINUUT = 30;    // de cron loopt van 7:30 tot en met 7:49, elke minuut een ronde
const TOEGESTANE_HOSTS = [/^fcm\.googleapis\.com$/, /\.push\.services\.mozilla\.com$/, /\.notify\.windows\.com$/, /^web\.push\.apple\.com$/, /\.push\.apple\.com$/];

const THEMAS = [
  ['mail', 'Mail', 'je mail', '2026-12-28'], ['overleg', 'Overleg', 'je overleg', '2027-01-04'],
  ['planning', 'Planning', 'je planning', '2027-01-11'], ['schrijven', 'Schrijven', 'je teksten', '2027-01-18'],
  ['lange-documenten', 'Lange documenten', 'lange documenten', '2027-01-25'], ['gesprekken', 'Gesprekken', 'lastige gesprekken', '2027-02-01'],
  ['presenteren', 'Presenteren', 'je presentatie', '2027-02-08'], ['beslissen', 'Beslissen', 'moeilijke keuzes', '2027-02-15'],
  ['feedback', 'Feedback', 'feedback', '2027-02-22'], ['leren', 'Leren', 'sneller leren', '2027-03-01'],
  ['veilig-werken-met-ai', 'Veilig werken met AI', 'veilig werken met AI', '2027-03-08'], ['klantcontact', 'Klantcontact', 'contact met klanten', '2027-03-15'],
  ['cijfers-en-excel', 'Cijfers en Excel', 'cijfers en Excel', '2027-03-22'], ['ideeen', 'Ideeën', 'nieuwe ideeën', '2027-03-29'],
  ['focus', 'Focus', 'meer focus', '2027-04-05'], ['samenwerken', 'Samenwerken', 'samenwerken', '2027-04-12'],
  ['beter-prompten', 'Beter prompten', 'betere prompts', '2027-04-19'],
];

// ---------- hulpjes ----------
const enc = new TextEncoder();
const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64u = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
const plak = (...delen) => { const uit = new Uint8Array(delen.reduce((n, d) => n + d.length, 0)); let p = 0; for (const d of delen) { uit.set(d, p); p += d.length; } return uit; };
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
async function hkdf(salt, ikm, info, lengte) {
  const sleutel = await crypto.subtle.importKey('raw', ikm, 'HKDF', false, ['deriveBits']);
  return new Uint8Array(await crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt, info }, sleutel, lengte * 8));
}
async function sha(tekst) { return b64u(await crypto.subtle.digest('SHA-256', enc.encode(tekst))); }

// Datum, weekdag, uur en minuut in Nederlandse tijd (zomer- en wintertijd gaan vanzelf goed).
export function nlTijd(nu = new Date()) {
  const d = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Amsterdam', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', weekday: 'short' }).formatToParts(nu).map((p) => [p.type, p.value]));
  return { datum: `${d.year}-${d.month}-${d.day}`, dag: d.weekday, uur: +d.hour, minuut: +d.minute };
}

// De melding van de dag, volgens het weekritme: ma, wo, vr een reel; di, do een carrousel.
export function meldingVan(datum, dag) {
  const t = Date.parse(datum + 'T00:00:00Z');
  const thema = THEMAS.find((th) => { const s = Date.parse(th[3] + 'T00:00:00Z'); return t >= s && t < s + 7 * 864e5; });
  if (!thema) return null;
  const [slug, naam, voor] = thema;
  if (dag === 'Mon' || dag === 'Wed' || dag === 'Fri') return { title: `Nieuwe reel: ${naam}`, body: `Een prompt voor ${voor}, in een halve minuut. Nu op @werkwijs.`, url: INSTAGRAM, tag: 'werkwijs-' + datum };
  if (dag === 'Tue') return { title: `3 prompts voor ${voor}`, body: 'De carrousel staat op @werkwijs. Kopieer de prompts op de site.', url: `${SITE}/prompts/${slug}/?ref=push-melding-${slug}`, tag: 'werkwijs-' + datum };
  if (dag === 'Thu') return { title: `Nieuwe carrousel: ${naam}`, body: `Meer uit ${voor} halen. Nu op @werkwijs.`, url: INSTAGRAM, tag: 'werkwijs-' + datum };
  return null;
}

// ---------- VAPID ----------
async function vapid(env) {
  let v = await env.PUSH.get('vapid', 'json');
  if (!v) {
    const paar = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign']);
    v = { publiek: b64u(await crypto.subtle.exportKey('raw', paar.publicKey)), prive: await crypto.subtle.exportKey('jwk', paar.privateKey) };
    await env.PUSH.put('vapid', JSON.stringify(v));
  }
  return v;
}
async function vapidKop(v, endpoint, cache) {
  const aud = new URL(endpoint).origin;
  if (!cache[aud]) {
    const sleutel = await crypto.subtle.importKey('jwk', v.prive, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
    const deel = b64u(enc.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' }))) + '.' + b64u(enc.encode(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: CONTACT })));
    const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, sleutel, enc.encode(deel));
    cache[aud] = `vapid t=${deel}.${b64u(sig)}, k=${v.publiek}`;
  }
  return cache[aud];
}

// ---------- versleutelen (RFC 8291, aes128gcm) ----------
export async function versleutel(sub, tekst) {
  const uaPubliek = unb64u(sub.keys.p256dh), auth = unb64u(sub.keys.auth);
  const eigen = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const eigenPubliek = new Uint8Array(await crypto.subtle.exportKey('raw', eigen.publicKey));
  const uaSleutel = await crypto.subtle.importKey('raw', uaPubliek, { name: 'ECDH', namedCurve: 'P-256' }, false, []);
  const gedeeld = new Uint8Array(await crypto.subtle.deriveBits({ name: 'ECDH', public: uaSleutel }, eigen.privateKey, 256));
  const ikm = await hkdf(auth, gedeeld, plak(enc.encode('WebPush: info\0'), uaPubliek, eigenPubliek), 32);
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const cek = await hkdf(salt, ikm, enc.encode('Content-Encoding: aes128gcm\0'), 16);
  const nonce = await hkdf(salt, ikm, enc.encode('Content-Encoding: nonce\0'), 12);
  const aes = await crypto.subtle.importKey('raw', cek, 'AES-GCM', false, ['encrypt']);
  const cijfer = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, aes, plak(enc.encode(tekst), new Uint8Array([2]))));
  return plak(salt, new Uint8Array([0, 0, 16, 0]), new Uint8Array([eigenPubliek.length]), eigenPubliek, cijfer);
}

async function stuur(env, v, cache, sub, melding) {
  const antwoord = await fetch(sub.endpoint, {
    method: 'POST',
    headers: { authorization: await vapidKop(v, sub.endpoint, cache), 'content-encoding': 'aes128gcm', 'content-type': 'application/octet-stream', ttl: '43200', urgency: 'normal' },
    body: await versleutel(sub, JSON.stringify(melding)),
  });
  // 404 en 410: de aanmelding bestaat niet meer, dus opruimen.
  if (antwoord.status === 404 || antwoord.status === 410) await env.PUSH.delete('sub:' + (await sha(sub.endpoint)));
  return antwoord.status;
}

function geldig(sub) {
  try {
    const u = new URL(sub.endpoint);
    return u.protocol === 'https:' && TOEGESTANE_HOSTS.some((r) => r.test(u.hostname)) && sub.endpoint.length < 700 &&
      typeof sub.keys.p256dh === 'string' && unb64u(sub.keys.p256dh).length === 65 && typeof sub.keys.auth === 'string' && unb64u(sub.keys.auth).length === 16;
  } catch (e) { return false; }
}

async function alleAanmeldingen(env) {
  const uit = []; let cursor;
  do {
    const blad = await env.PUSH.list({ prefix: 'sub:', cursor });
    for (const k of blad.keys) if (k.metadata && k.metadata.endpoint) uit.push(k.metadata);
    cursor = blad.list_complete ? undefined : blad.cursor;
  } while (cursor);
  return uit;
}

// ---------- themapagina's uit de database ----------
// KV-sleutel "themas": { slug: { naam, start, title, h1, omschrijving, intro, prompts, letop, slot } }.
// Per prompt: titel, kort (het woord voor het sprongetje bovenaan; zonder kort staat daar de titel), wanneer, prompt, waarom, voorbeeld, aanpassen.
// Alles gaat pas naar buiten vanaf de datum in "start"; de vorm komt uit /prompts/sjabloon/ op de site.
const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const alineas = (t) => String(t).split('\n').map((x) => `<p>${esc(x)}</p>`).join('');
const punten = (l) => '<ul>' + l.map((x) => `<li>${esc(x)}</li>`).join('') + '</ul>';
const kopieer = (t) => `<button class="copy" type="button" data-copy="${esc(t)}" hidden>Kopieer</button><span class="copied" role="status"></span>`;

const MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'];
const LES_GEGEVENS = '<a href="../../ai-101/klantgegevens-in-ai-chats/">Klantgegevens in AI-chats</a>';
// "Let op": achter de eerste zin over persoonsgegevens, namen of vertrouwelijke stukken komt een link naar de les daarover.
export function maakLetop(lijst) {
  let gelinkt = false;
  return '<ul>' + lijst.map((x) => {
    const link = !gelinkt && /persoonsgegevens|namen|zonder naam|naam, adres|privé|vertrouwelijk/i.test(x); if (link) gelinkt = true;
    return `<li>${esc(x)}${link ? ` Lees ook ${LES_GEGEVENS}.` : ''}</li>`;
  }).join('') + '</ul>';
}
// Het slotblok noemt het eerstvolgende thema uit THEMAS, gerekend vanaf vandaag. Zo klopt het ook op een pagina van een eerdere week.
export function maakVolgende(datum) {
  const v = THEMAS.find((t) => t[3] > datum);
  if (!v) return `<h2>Alle ${THEMAS.length} thema's staan online</h2><p>${THEMAS.length * 3} prompts, gratis te kopiëren. Volg @werkwijs voor wat er nog komt.</p>`;
  const [, naam, , start] = v, [, maand, dag] = start.split('-');
  return `<h2>Volgende week: ${esc(naam)}</h2><p>Maandag ${+dag} ${MAANDEN[+maand - 1]}: 3 prompts voor ${esc(naam.charAt(0).toLowerCase() + naam.slice(1))}. Volg @werkwijs, dan mis je ze niet.</p>`;
}

export async function verschenen(env, datum) {
  const alles = (await env.PUSH.get('themas', { type: 'json', cacheTtl: 300 })) || {};
  return Object.fromEntries(Object.entries(alles).filter(([, d]) => d.start && d.start <= datum));
}
export function maakBlok(slug, d) {
  const kaarten = d.prompts.map((p, i) => p.prompt
    ? `<div class="prompt"><span class="pl">Prompt ${i + 1} van ${d.prompts.length}</span><p class="pt">${esc(p.prompt)}</p><div class="pv"><span class="bij">${esc(p.bij || '')}</span>${kopieer(p.prompt)}</div></div>`
    : `<div class="prompt lijst"><span class="pl">${esc(p.label)}</span>${punten(p.lijst)}</div>`).join('');
  return `<div class="rij">${kaarten}</div><p class="uitleg"><a href="prompts/${slug}/">Uitleg en voorbeelden bij dit thema</a></p>\n`;
}
export function maakPagina(sjabloon, slug, d, datum = nlTijd().datum) {
  const url = `${SITE}/prompts/${slug}/`;
  // Sprongetjes naar de prompts, direct onder de intro. Het anker staat op de kop, zodat de meting van de kopieerknoppen gelijk blijft.
  const sprong = d.prompts.length > 1 ? '<nav class="sprong" aria-label="Naar een prompt">' + d.prompts.map((p, i) => `<a href="#prompt-${i + 1}">${esc(p.kort || p.titel)}</a>`).join('') + '</nav>' : '';
  const inhoud = d.prompts.map((p, i) => `<section><h2 id="prompt-${i + 1}">${i + 1}. ${esc(p.titel)}</h2>\n${alineas(p.wanneer)}\n<div class="prompt">${p.prompt ? `<p>${esc(p.prompt)}</p><div class="pv">${kopieer(p.prompt)}</div>` : punten(p.lijst)}</div>\n` +
    `<h3>Waarom dit werkt</h3>${alineas(p.waarom)}\n<h3>Voorbeeld</h3><div class="kader"><p class="vb">${esc(p.voor_label)}</p>${alineas(p.voor)}<p class="vb">${esc(p.na_label)}</p>${alineas(p.na)}</div>\n` +
    `<h3>${p.prompt ? 'Pas hem aan' : 'Zo pak je het aan'}</h3>${punten(p.aanpassen)}</section>`).join('\n');
  const org = { '@type': 'Organization', '@id': SITE + '/#organisatie', name: 'Werkwijs', url: SITE + '/', logo: SITE + '/logo-512.png' };
  const ld = JSON.stringify({ '@context': 'https://schema.org', '@graph': [
    { '@type': 'Article', headline: d.h1, description: d.omschrijving, inLanguage: 'nl', url, mainEntityOfPage: url, image: SITE + '/deelbeeld.png', datePublished: d.start, dateModified: d.gewijzigd || d.start, author: org, publisher: org },
    { '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, name: 'Werkwijs', item: SITE + '/' }, { '@type': 'ListItem', position: 2, name: 'Prompts: ' + d.naam, item: url }] }] }).replace(/</g, '\\u003c');
  const vul = { slug, url, title: esc(d.title), h1: esc(d.h1), omschrijving: esc(d.omschrijving), naam: esc(d.naam), intro: esc(d.intro), sprong, inhoud, letop: maakLetop(d.letop), slot: alineas(d.slot),
    volgende: maakVolgende(datum), blauwdruk: esc(String(d.slot).replace(/\s*\n\s*/g, ' ')), ld };
  return sjabloon.replace('<meta name="robots" content="noindex">\n', '').replace(/\{\{(\w+)\}\}/g, (heel, k) => (k in vul ? vul[k] : heel));
}
// Vult de sitemap van de site aan met de verschenen thema's. De homepage krijgt de datum van het nieuwste thema,
// want daar verandert dan ook iets. Een datum ligt nooit voor de verschijndatum.
const laatste = (...datums) => datums.filter(Boolean).sort().pop();
export function maakSitemap(xml, open) {
  const nieuwste = laatste(...Object.values(open).map((d) => d.start));
  const regels = Object.entries(open).filter(([s]) => !xml.includes(`<loc>${SITE}/prompts/${s}/</loc>`))
    .map(([s, d]) => `  <url><loc>${SITE}/prompts/${s}/</loc><lastmod>${laatste(d.start, d.gewijzigd)}</lastmod></url>\n`).join('');
  return xml.replace(/(<loc>https:\/\/werkwijs\.app\/<\/loc><lastmod>)([\d-]+)/, (heel, voor, datum) => voor + laatste(datum, nieuwste))
    .replace('</urlset>', () => regels + '</urlset>');
}
const kaleNietGevonden = () => new Response('<!DOCTYPE html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Niet gevonden | Werkwijs</title><h1>Deze pagina is er niet, of nog niet</h1><p>Elke maandag verschijnt er een thema.</p><p><a href="/#prompts">Bekijk de prompts die er al staan</a></p></html>', {
  status: 404, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'content-security-policy': "default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'", 'x-content-type-options': 'nosniff' } });
// Een thema dat er niet is, of nog niet: dezelfde 404-pagina als de rest van de site. Lukt het ophalen niet, dan een korte tekst.
const KOPPEN = ['content-security-policy', 'x-content-type-options', 'x-frame-options', 'referrer-policy'];
async function nietGevonden() {
  try {
    const r = await fetch(SITE + '/404.html');
    if ((r.headers.get('content-type') || '').startsWith('text/html') && (r.ok || r.status === 404)) {
      const koppen = new Headers({ 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' });
      for (const k of KOPPEN) if (r.headers.get(k)) koppen.set(k, r.headers.get(k));
      return new Response(await r.text(), { status: 404, headers: koppen });
    }
  } catch (e) {}
  return kaleNietGevonden();
}

async function pagina(request, env, pad) {
  if (request.method !== 'GET' && request.method !== 'HEAD') return new Response(null, { status: 405 });
  if (pad === '/prompts/kopieer.js') return fetch(request);
  const open = await verschenen(env, nlTijd().datum);
  if (pad === '/sitemap.xml') {
    const r = await fetch(SITE + pad); if (!r.ok) return r;
    return new Response(maakSitemap(await r.text(), open), { headers: { 'content-type': 'text/xml; charset=utf-8', 'cache-control': 'public, max-age=300', 'x-content-type-options': 'nosniff' } });
  }
  if (pad === '/llms.txt') {
    const r = await fetch(SITE + pad); if (!r.ok) return r;
    return new Response((await r.text()).replace(/\/#thema-([a-z-]+)/g, (heel, s) => (open[s] ? `/prompts/${s}/` : heel)), { headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'public, max-age=3600', 'x-content-type-options': 'nosniff' } });
  }
  const m = pad.match(/^\/prompts\/([a-z-]+)(\/|\/index\.html|\/blok\.html)?$/);
  if (!m || !Object.hasOwn(open, m[1])) return nietGevonden();
  const [, slug, rest] = m;
  if (rest === '/blok.html') return new Response(maakBlok(slug, open[slug]), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', 'x-content-type-options': 'nosniff', 'x-robots-tag': 'noindex' } });
  if (rest !== '/') return Response.redirect(`${SITE}/prompts/${slug}/`, 301);
  const r = await fetch(SITE + '/prompts/sjabloon/'); if (!r.ok) return r;
  const koppen = new Headers({ 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300' });
  for (const k of KOPPEN) if (r.headers.get(k)) koppen.set(k, r.headers.get(k));
  return new Response(maakPagina(await r.text(), slug, open[slug], nlTijd().datum), { headers: koppen });
}

export default {
  async fetch(request, env) {
    const pad = new URL(request.url).pathname;
    if (pad === '/sitemap.xml' || pad === '/llms.txt' || pad.startsWith('/prompts/')) return pagina(request, env, pad);
    if (request.method === 'GET' && pad === '/push/sleutel') return json({ sleutel: (await vapid(env)).publiek });
    if (request.method === 'GET' && pad === '/push/stand') return json({ aanmeldingen: (await alleAanmeldingen(env)).length });
    if (request.method === 'POST' && (pad === '/push/aan' || pad === '/push/uit')) {
      const bron = request.headers.get('origin');
      if (bron && bron !== SITE) return json({ fout: 'herkomst' }, 403);
      let data; try { data = JSON.parse((await request.text()).slice(0, 2000)); } catch (e) { return json({ fout: 'invoer' }, 400); }
      if (pad === '/push/uit') {
        if (typeof data.endpoint !== 'string') return json({ fout: 'invoer' }, 400);
        await env.PUSH.delete('sub:' + (await sha(data.endpoint)));
        return json({ ok: true });
      }
      const sub = { endpoint: data.endpoint, keys: { p256dh: data.keys && data.keys.p256dh, auth: data.keys && data.keys.auth } };
      if (!geldig(sub)) return json({ fout: 'invoer' }, 400);
      const sleutel = 'sub:' + (await sha(sub.endpoint));
      const nieuw = !(await env.PUSH.getWithMetadata(sleutel)).metadata;
      // De aanmelding staat in de metadata, zodat het verzenden met alleen een lijst toe kan.
      await env.PUSH.put(sleutel, '1', { metadata: sub });
      let status = null;
      if (nieuw) status = await stuur(env, await vapid(env), {}, sub, { title: 'Meldingen staan aan', body: 'Elke werkdag om 7:30 een seintje als de nieuwe post van @werkwijs online staat.', url: SITE + '/', tag: 'werkwijs-welkom' });
      return json({ ok: true, welkom: status });
    }
    return json({ fout: 'niet gevonden' }, 404);
  },

  // Cron: elke minuut van :30 tot en met :49 in de UTC-uren 5 en 6, op werkdagen. Alleen het uur dat in Nederland 7 uur is doet iets.
  async scheduled(event, env, ctx) {
    const nu = nlTijd(new Date(event.scheduledTime));
    if (nu.uur !== 7) return;
    const melding = meldingVan(nu.datum, nu.dag);
    if (!melding) return;
    const ronde = nu.minuut - EERSTE_MINUUT;
    const lijst = (await alleAanmeldingen(env)).sort((a, b) => (a.endpoint < b.endpoint ? -1 : 1)).slice(ronde * PER_RONDE, (ronde + 1) * PER_RONDE);
    if (!lijst.length) return;
    const v = await vapid(env), cache = {};
    await Promise.allSettled(lijst.map((sub) => stuur(env, v, cache, sub, melding)));
  },
};
