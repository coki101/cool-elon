import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
test('landing has all navigation targets and local artwork',async()=>{
const html=await readFile('public/index.html','utf8');
for(const id of ['home','about','culture','token','roadmap','community']){assert.ok(html.includes('id="'+id+'"'));assert.ok(html.includes('href="#'+id+'"'))}
assert.ok(!/Launch App|AI Intelligence|Attention Radar/.test(html));
assert.ok(html.includes('data-ca'));assert.ok(html.includes('data-copy'));assert.ok(html.includes('BUY $COOL'));
for(const path of ['mascot.webp','logo.webp','favicon.png'])await access('public/assets/'+path);
});
test('original art and accessible motion controls are present',async()=>{
const css=await readFile('public/styles.css','utf8'),js=await readFile('public/app.js','utf8');
assert.ok(css.includes('prefers-reduced-motion'));assert.ok(css.includes('@keyframes breathe'));
assert.ok(js.includes('IntersectionObserver'));assert.ok(js.includes('pointermove'));
assert.ok(js.includes('/api/market'));assert.ok(js.includes('navigator.clipboard'));
});