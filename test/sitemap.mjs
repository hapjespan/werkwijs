// Speelt elke dag van 28 december 2026 tot en met 30 april 2027 na: thema's in de sitemap precies vanaf hun startdatum.
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import worker from '../src/index.js';
const bron = readFileSync(new URL('../src/index.js', import.meta.url), 'utf8');
const lijst = [...bron.matchAll(/\['([a-z-]+)', '[^']+', '[^']+', '(\d{4}-\d\d-\d\d)'\]/g)].map((m) => [m[1], m[2]]);
assert.equal(lijst.length, 17);
const themas = Object.fromEntries(lijst.map(([s, start]) => [s, { naam: s, start, gewijzigd: '2026-12-28' }]));
const env = { PUSH: { get: async () => themas } };
const kaal = '<urlset>\n  <url><loc>https://werkwijs.app/</loc><lastmod>2026-12-28</lastmod></url>\n</urlset>\n';
globalThis.fetch = async () => new Response(kaal);
const Echt = Date; let nu;
globalThis.Date = class extends Echt { constructor(...a) { super(...(a.length ? a : [nu])); } static now() { return nu; } };
const haal = async (pad) => worker.fetch(new Request('https://werkwijs.app' + pad), env);
let n = 0;
for (let t = Echt.UTC(2026, 11, 28, 6); t < Echt.UTC(2027, 4, 1); t += 864e5) {
  nu = t; const datum = new Echt(t).toISOString().slice(0, 10);
  const xml = await (await haal('/sitemap.xml')).text();
  const open = lijst.filter(([, d]) => d <= datum);
  assert.deepEqual([...xml.matchAll(/prompts\/([a-z-]+)\/<\/loc><lastmod>([\d-]+)/g)].map((m) => [m[1], m[2]]), open, datum);
  assert.equal(xml.match(/app\/<\/loc><lastmod>([\d-]+)/)[1], open.at(-1)[1]); n++;
}
// Rond middernacht Nederlandse tijd
nu = Echt.UTC(2027, 0, 3, 22, 59); assert(!(await (await haal('/sitemap.xml')).text()).includes('overleg'));
nu = Echt.UTC(2027, 0, 3, 23, 1); assert((await (await haal('/sitemap.xml')).text()).includes('overleg'));
console.log(n + ' dagen goed, 17 themas, middernacht goed');
