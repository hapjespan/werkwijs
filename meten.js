/* Werkwijs meten: klikmetingen naar de dataLayer en de keuze voor statistieken. */
(function () {
  'use strict';
  var dl = window.dataLayer = window.dataLayer || [];
  function gtag() { dl.push(arguments); }
  var EN = (document.documentElement.lang || 'nl').slice(0, 2) === 'en';
  var VELDEN = ['klik_tekst', 'klik_doel', 'klik_plek', 'thema', 'prompt_nr'];

  function stuur(naam, data) {
    var o = { event: naam, ref: window.wwRef || undefined };
    // Lege velden expliciet leegmaken, anders blijft de waarde van de vorige klik hangen in de dataLayer.
    VELDEN.forEach(function (v) { o[v] = data && data[v] != null && data[v] !== '' ? data[v] : undefined; });
    dl.push(o);
  }
  function schoon(t) { return (t || '').replace(/\s+/g, ' ').trim().slice(0, 80); }
  function plek(el) {
    if (el.closest('.dock')) return 'dock';
    if (el.closest('.week')) return 'weekkaart';
    if (el.closest('.ww-meten')) return 'cookiemelding';
    var s = el.closest('section[id], header, footer, main');
    return s ? (s.id || s.tagName.toLowerCase()) : 'pagina';
  }
  function themaVan(el) {
    var d = el.closest('details.thema');
    if (d) return d.id.replace('thema-', '');
    if (el.closest('.week')) return schoon((document.getElementById('weeknaam') || {}).textContent).toLowerCase().replace(/\s+/g, '-');
    return '';
  }
  function promptNr(el) {
    var p = el.closest('.prompt');
    if (!p || !p.parentNode) return '';
    return Array.prototype.indexOf.call(p.parentNode.querySelectorAll('.prompt'), p) + 1;
  }

  document.addEventListener('click', function (e) {
    var t = e.target; if (!t || !t.closest) return;

    var c = t.closest('.copy');
    if (c) {
      if (/@/.test(c.dataset.copy || '') && !c.closest('.prompt')) stuur('ww_mailadres_kopie', { klik_tekst: schoon(c.textContent), klik_plek: plek(c) });
      else stuur('ww_prompt_kopie', { klik_tekst: schoon(c.dataset.copy), klik_plek: plek(c), thema: themaVan(c), prompt_nr: promptNr(c) });
      return;
    }
    var tab = t.closest('.tabs button');
    if (tab) { stuur('ww_prompt_tab', { klik_plek: 'weekkaart', thema: themaVan(tab), prompt_nr: schoon(tab.textContent) }); return; }

    var knop = t.closest('[data-ww-keuze]');
    if (knop) { kies(knop.getAttribute('data-ww-keuze')); return; }
    if (t.closest('[data-ww-voorkeur]')) { e.preventDefault(); toon(true); return; }

    var a = t.closest('a[href]'); if (!a) return;
    var href = a.getAttribute('href') || '', d = { klik_tekst: schoon(a.textContent) || schoon(a.getAttribute('aria-label')), klik_plek: plek(a) };
    if (/^mailto:/i.test(href) || /email-protection/.test(href)) {
      var ond = /[?&]subject=([^&]*)/i.exec(href), onderwerp = '';
      try { onderwerp = ond ? decodeURIComponent(ond[1]) : ''; } catch (x) {}
      d.klik_doel = onderwerp || 'mail';
      stuur('ww_mail', d);
    } else if (/instagram\.com/i.test(href)) {
      d.klik_doel = 'instagram'; stuur('ww_instagram', d);
    } else if (href.charAt(0) === '#') {
      d.klik_doel = href;
      if (href.indexOf('#thema-') === 0) d.thema = href.replace('#thema-', '');
      stuur(a.closest('.navlinks, .brand') ? 'ww_nav' : (a.classList.contains('btn') ? 'ww_cta' : 'ww_link'), d);
    } else {
      d.klik_doel = href.replace(/^https?:\/\//, '').slice(0, 80);
      stuur(a.classList.contains('btn') ? 'ww_cta' : 'ww_link', d);
    }
  }, true);

  // Een thema openklappen (toggle borrelt niet op, dus luisteren in de capture-fase).
  var klaar = false;
  setTimeout(function () { klaar = true; }, 0);
  document.addEventListener('toggle', function (e) {
    var d = e.target;
    if (!klaar || !d || !d.classList) return;
    if (d.classList.contains('thema') && d.open) stuur('ww_thema_open', { thema: d.id.replace('thema-', ''), klik_plek: 'prompts' });
    else if (d.tagName === 'DETAILS' && d.open && d.closest('#vragen')) stuur('ww_vraag_open', { klik_tekst: schoon((d.querySelector('summary') || {}).textContent), klik_plek: 'vragen' });
  }, true);

  // Keuze voor statistieken: standaard uit. Zonder "ja" wordt Google Tag Manager niet geladen (zie het script in de head).
  // Beide knoppen zien er gelijk uit en staan op dezelfde laag: weigeren is even makkelijk als toestaan.
  var TEKST = EN
    ? { kop: 'Help Werkwijs make better prompts and tips.', t: 'Analytics cookies from Google Analytics show which prompts and buttons are used most. If you choose No, nothing is sent to Google. No ads.', ja: 'Yes, fine', nee: 'No', meer: 'Privacy and cookies', link: 'Cookie choice', lbl: 'Cookie choice for statistics' }
    : { kop: 'Help Werkwijs aan betere prompts en tips.', t: 'Met analytische cookies van Google Analytics is te zien welke prompts en knoppen het meest gebruikt worden. Kies je Nee, dan gaat er niets naar Google. Geen advertenties.', ja: 'Ja, prima', nee: 'Nee', meer: 'Privacy en cookies', link: 'Cookievoorkeur', lbl: 'Cookiekeuze voor statistieken' };
  var wortel = (document.currentScript && document.currentScript.getAttribute('data-wortel')) || '';
  var privacy = wortel + (EN ? 'en/privacy.html' : 'privacy.html');
  var balk = null;

  function keuze() { try { var k = localStorage.getItem('ww_meten'); return k === 'ja' || k === 'nee' ? k : null; } catch (e) { return null; } }
  // Analytics-cookies weghalen na intrekken, op elk domeinniveau waarop ze gezet kunnen zijn.
  function wisCookies() {
    var delen = location.hostname.split('.'), domeinen = [''];
    for (var i = 0; i < delen.length - 1; i++) domeinen.push('; domain=.' + delen.slice(i).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var naam = c.split('=')[0].trim();
      if (!/^_ga/.test(naam) && naam !== '_gid') return;
      domeinen.forEach(function (d) { document.cookie = naam + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d; });
    });
  }
  function kies(k) {
    try { localStorage.setItem('ww_meten', k); localStorage.setItem('ww_meten_op', Date.now()); } catch (e) {}
    gtag('consent', 'update', { analytics_storage: k === 'ja' ? 'granted' : 'denied' });
    try { if (k === 'ja' && window.wwRef) sessionStorage.setItem('ww_ref', window.wwRef); if (k !== 'ja') sessionStorage.removeItem('ww_ref'); } catch (e) {}
    dl.push({ event: 'ww_toestemming', toestemming: k });
    if (balk) { balk.remove(); balk = null; }
    if (k === 'ja') { if (window.wwGTM) window.wwGTM(); return; }
    wisCookies();
    // Was Tag Manager al geladen, dan de pagina opnieuw laden zodat er niets meer naar Google gaat.
    if (window.wwGTMGeladen && window.wwGTMGeladen()) location.reload();
  }
  function stijl() {
    if (document.getElementById('ww-meten-stijl')) return;
    var st = document.createElement('style'); st.id = 'ww-meten-stijl';
    st.textContent = '.ww-meten{position:fixed;left:16px;right:16px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:40;max-width:520px;margin:0 auto;background:#17171C;color:#fff;border-radius:16px;padding:18px 20px;font:400 15px/1.5 Inter,system-ui,sans-serif;box-shadow:0 12px 32px rgba(23,23,28,.28)}' +
      '.ww-meten p{margin:0}.ww-meten strong{font-weight:600}.ww-meten a{color:#fff;text-underline-offset:3px}' +
      '.ww-meten .ww-rij{display:flex;flex-wrap:wrap;align-items:center;gap:10px 12px;margin-top:14px}' +
      '.ww-meten button{font:600 15px/1 Inter,system-ui,sans-serif;min-height:44px;min-width:96px;padding:0 18px;border-radius:999px;border:1.5px solid #fff;background:#fff;color:#17171C;cursor:pointer}' +
      '.ww-meten button:focus-visible,.ww-meten a:focus-visible{outline:3px solid #FE551C;outline-offset:3px}' +
      '.ww-voorkeur{background:none;border:0;padding:8px 0;font:inherit;color:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}';
    document.head.appendChild(st);
  }
  function toon(focus) {
    if (balk) { if (focus) balk.querySelector('button').focus(); return; }
    stijl();
    balk = document.createElement('div');
    balk.className = 'ww-meten'; balk.setAttribute('role', 'region'); balk.setAttribute('aria-label', TEKST.lbl);
    var p = document.createElement('p'), k = document.createElement('strong'); k.textContent = TEKST.kop; p.appendChild(k); p.appendChild(document.createTextNode(' ' + TEKST.t)); balk.appendChild(p);
    var rij = document.createElement('div'); rij.className = 'ww-rij';
    [['nee', TEKST.nee], ['ja', TEKST.ja]].forEach(function (k) {
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-ww-keuze', k[0]); b.textContent = k[1]; rij.appendChild(b);
    });
    var m = document.createElement('a'); m.href = privacy; m.textContent = TEKST.meer; rij.appendChild(m);
    balk.appendChild(rij);
    document.body.appendChild(balk);
    if (focus) balk.querySelector('button').focus();
  }
  function start() {
    // Link in de voet om de keuze later te wijzigen.
    var voet = document.querySelector('.footlinks, .foot nav');
    if (voet && !voet.querySelector('[data-ww-voorkeur]')) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'ww-voorkeur'; b.setAttribute('data-ww-voorkeur', ''); b.textContent = TEKST.link;
      voet.appendChild(b);
      stijl();
    }
    // Geeft de browser al een bezwaar door (Global Privacy Control), dan geldt dat als nee en blijft de melding weg.
    if (!keuze() && !navigator.globalPrivacyControl) toon(false);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
