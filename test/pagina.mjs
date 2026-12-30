// Themapagina: slotblok met het volgende thema, sprongetjes naar de prompts en de link in "Let op". De teksten hier zijn proeftekst.
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { maakPagina, maakVolgende, maakLetop } from '../src/index.js';
const bron = readFileSync(new URL('../src/index.js', import.meta.url), 'utf8');
const lijst = [...bron.matchAll(/\['([a-z-]+)', '([^']+)', '[^']+', '(\d{4}-\d\d-\d\d)'\]/g)].map((m) => [m[1], m[2], m[3]]);
assert.equal(lijst.length, 17);
// Elk thema begint op een maandag, want het slotblok zegt "Maandag".
for (const [, , start] of lijst) assert.equal(new Date(start + 'T12:00:00Z').getUTCDay(), 1, start);

// Het volgende thema telt vanaf vandaag, niet vanaf het thema van de pagina.
assert.equal(maakVolgende('2026-12-30'), '<h2>Volgende week: Overleg</h2><p>Maandag 4 januari: 3 prompts voor overleg. Volg @werkwijs, dan mis je ze niet.</p>');
assert(maakVolgende('2027-01-03').includes('Maandag 4 januari'));
assert(maakVolgende('2027-01-04').includes('Volgende week: Planning</h2><p>Maandag 11 januari: 3 prompts voor planning.'));
assert(maakVolgende('2027-03-07').includes('Maandag 8 maart: 3 prompts voor veilig werken met AI.'));
assert(maakVolgende('2027-03-21').includes('3 prompts voor cijfers en Excel.'));
assert(maakVolgende('2027-04-18').includes('Volgende week: Beter prompten'));
// Na het laatste thema staat er geen datum meer.
for (const datum of ['2027-04-19', '2027-06-01']) { const t = maakVolgende(datum); assert(t.includes("Alle 17 thema's staan online") && t.includes('51 prompts') && !t.includes('Maandag')); }
for (let t = Date.UTC(2026, 11, 28); t < Date.UTC(2027, 3, 19); t += 864e5) {
  const datum = new Date(t).toISOString().slice(0, 10), v = lijst.find(([, , s]) => s > datum);
  assert(maakVolgende(datum).startsWith(`<h2>Volgende week: ${v[1]}</h2>`), datum);
}

// "Let op": alleen de eerste zin over persoonsgegevens krijgt de link, en tekst uit de database blijft tekst.
const letop = maakLetop(['Haal persoonsgegevens weg <b>', 'Lees na.', 'Nog eens persoonsgegevens.']);
assert.equal(letop.match(/klantgegevens-in-ai-chats/g).length, 1);
assert(letop.startsWith('<ul><li>Haal persoonsgegevens weg &lt;b&gt; Lees ook <a href="../../ai-101/klantgegevens-in-ai-chats/">Klantgegevens in AI-chats</a>.</li><li>Lees na.</li>'));
assert(!maakLetop(['Lees na.']).includes('<a '));

const prompt = (titel, kort) => ({ titel, kort, wanneer: 'Wanneer.', prompt: 'Doe "dit".', waarom: 'Daarom.', voor_label: 'Eerst', voor: 'Voor.', na_label: 'Daarna', na: 'Na.', aanpassen: ['Zo.'] });
const thema = { naam: 'Mail', start: '2026-12-28', title: 'Titel | Werkwijs', h1: 'Kop', omschrijving: 'Omschrijving', intro: 'Intro.', prompts: [prompt('Eerste titel', 'Eerste'), prompt('Tweede titel'), prompt('Derde titel', 'Derde')], letop: ['Geen persoonsgegevens.'], slot: 'Regel een.\nRegel twee.' };
const nieuw = '<title>{{title}}</title>\n<meta name="robots" content="noindex">\n<p>{{intro}}</p>\n{{sprong}}\n{{inhoud}}\n{{letop}}\n<section>{{volgende}}<p><a href="../../#blauwdrukken">{{blauwdruk}}</a></p></section>';
const uit = maakPagina(nieuw, 'mail', thema, '2026-12-30');
assert(!uit.includes('{{') && !uit.includes('noindex'));
assert(uit.includes('<nav class="sprong" aria-label="Naar een prompt"><a href="#prompt-1">Eerste</a><a href="#prompt-2">Tweede titel</a><a href="#prompt-3">Derde</a></nav>'));
for (const n of [1, 2, 3]) assert.equal(uit.split(`id="prompt-${n}"`).length, 2);
assert(uit.includes('<h2>Volgende week: Overleg</h2>') && uit.includes('<a href="../../#blauwdrukken">Regel een. Regel twee.</a>'));
assert(uit.includes('data-copy="Doe &quot;dit&quot;."'));
// Het sjabloon van voor deze wijziging blijft werken: de Worker kan dus eerder live dan de site.
const oud = maakPagina('<h2>Vaker nodig?</h2>{{slot}}{{letop}}', 'mail', thema, '2026-12-30');
assert(oud.startsWith('<h2>Vaker nodig?</h2><p>Regel een.</p><p>Regel twee.</p><ul>') && !oud.includes('{{'));
console.log('themapagina goed: volgend thema op elke dag, sprongetjes, link in Let op, oud sjabloon');
