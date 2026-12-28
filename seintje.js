/* Werkwijs seintje: aan- en afmelden voor de melding van 7:30. Vraagt pas om toestemming na een klik op de knop. */
(function () {
  'use strict';
  var blok = document.getElementById('seintje');
  if (!blok) return;
  var tekst = blok.querySelector('[data-seintje-tekst]'), knop = blok.querySelector('[data-seintje-knop]');
  var ua = navigator.userAgent || '';
  var kan = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  var ios = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var inApp = /Instagram|FBAN|FBAV|FB_IAB/.test(ua);
  var STANDAARD = 'Krijg een melding zodra de nieuwe post van @werkwijs online staat. Uitzetten kan altijd.';

  function toon(t, knopTekst, actie) {
    tekst.textContent = t;
    knop.hidden = !knopTekst;
    if (knopTekst) { knop.textContent = knopTekst; knop.disabled = false; knop.onclick = actie; }
    blok.hidden = false;
  }
  function sleutelBytes(s) {
    var b = atob(s.replace(/-/g, '+').replace(/_/g, '/')), uit = new Uint8Array(b.length);
    for (var i = 0; i < b.length; i++) uit[i] = b.charCodeAt(i);
    return uit;
  }
  function stuur(pad, data) {
    return fetch(pad, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) }).then(function (r) { if (!r.ok) throw new Error('server ' + r.status); return r.json(); });
  }
  function staatAan() { toon('Meldingen staan aan. Elke werkdag om 7:30 krijg je een seintje.', 'Zet meldingen uit', uit); }
  function staatUit() { toon(STANDAARD, 'Zet meldingen aan', aan); }
  function mislukt() { toon('Dat lukte niet. Probeer het later nog een keer.', 'Zet meldingen aan', aan); }

  function aan() {
    knop.disabled = true;
    navigator.serviceWorker.register('/sw.js').then(function () { return navigator.serviceWorker.ready; }).then(function (reg) {
      return Notification.requestPermission().then(function (keuze) {
        if (keuze !== 'granted') { if (keuze === 'denied') geblokkeerd(); else staatUit(); return null; }
        return fetch('/push/sleutel').then(function (r) { return r.json(); }).then(function (d) {
          return reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: sleutelBytes(d.sleutel) });
        }).then(function (sub) { return stuur('/push/aan', sub.toJSON()); }).then(staatAan);
      });
    }).catch(mislukt);
  }
  function uit() {
    knop.disabled = true;
    navigator.serviceWorker.getRegistration('/').then(function (reg) { return reg && reg.pushManager.getSubscription(); }).then(function (sub) {
      if (!sub) return;
      var adres = sub.endpoint;
      return sub.unsubscribe().then(function () { return stuur('/push/uit', { endpoint: adres }); });
    }).then(staatUit).catch(staatUit);
  }
  function geblokkeerd() { toon('Meldingen zijn in je browser geblokkeerd voor deze site. Zet ze weer aan via het slotje naast het adres.', null); }

  if (!kan) {
    if (inApp) toon('Meldingen werken niet in de browser van Instagram. Open werkwijs.app in je eigen browser (menu rechtsboven) en zet ze daar aan.', null);
    else if (ios) toon('Op iPhone en iPad: tik op Delen, kies "Zet op beginscherm" en open Werkwijs daarna vanaf je beginscherm. Daar kun je de meldingen aanzetten.', null);
    return; // andere browsers zonder meldingen: het blok blijft verborgen
  }
  if (Notification.permission === 'denied') { geblokkeerd(); return; }
  navigator.serviceWorker.getRegistration('/').then(function (reg) { return reg ? reg.pushManager.getSubscription() : null; }).then(function (sub) {
    if (sub && Notification.permission === 'granted') staatAan(); else staatUit();
  }).catch(staatUit);
})();
