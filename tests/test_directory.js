// Offline DOM-level regression tests for the public directory. No npm dependencies.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const root = path.join(__dirname, '..');
const rows = JSON.parse(fs.readFileSync(path.join(root, 'docs/tools.json'), 'utf8'));

class Element {
  constructor(tag = 'div') { this.tagName = tag; this.children = []; this.listeners = {}; this.value = ''; this.hidden = false; this.textContent = ''; }
  append(...children) { this.children.push(...children); if (this.tagName === 'select' && this.children.length && !this.value) this.value = this.children[0].value; }
  replaceChildren(...children) { this.children = []; this.value = ''; this.append(...children); }
  addEventListener(type, callback) { this.listeners[type] = callback; }
  change(value) { this.value = value; this.listeners.change?.(); }
  get selectedIndex() { return this.children.findIndex(c => c.value === this.value); }
  set selectedIndex(i) { this.value = this.children[i]?.value ?? ''; }
}

async function fixture(data = rows) {
  const ids = ['q','cat','cards','count','empty','task','level','budget','recommendations','compare-a','compare-b','comparison'];
  const elements = Object.fromEntries(ids.map(id => [id, new Element(['cat','task','level','budget','compare-a','compare-b'].includes(id) ? 'select' : 'div')]));
  elements.task.value = 'local-ai'; elements.level.value = 'beginner'; elements.budget.value = 'free';
  const document = { querySelector: sel => elements[sel.slice(1)], getElementById: id => elements[id], createElement: tag => new Element(tag) };
  vm.runInNewContext(fs.readFileSync(path.join(root,'docs/app.js'),'utf8'), {document, fetch: async () => ({ok:true,json:async()=>data})});
  await new Promise(resolve=>setImmediate(resolve));
  return elements;
}

test('category filter includes every published category and filters properly', async () => {
  const f = await fixture();
  assert.equal(f.cards.children.length, rows.length);
  const categories = [...new Set(rows.map(t=>t.category))].sort();
  assert.deepEqual(f.cat.children.map(o=>o.value).sort(), ['', ...categories]);
  for (const category of categories) {
    f.cat.change(category);
    assert.equal(f.cards.children.length, rows.filter(t=>t.category===category).length, category);
  }
  f.cat.change(''); f.q.value='Cursor'; f.q.listeners.input();
  assert.equal(f.count.textContent,'1 tool');
  assert.ok(f.cards.children[0].children.some(c=>c.tagName==='h3' && c.textContent==='Grok Build (formerly Cursor)'));
  f.q.value='Grok Build'; f.q.listeners.input();
  assert.equal(f.count.textContent,'1 tool');
  f.q.value='nonexistent_tool_test'; f.q.listeners.input();
  assert.equal(f.cards.children.length,0); assert.equal(f.empty.hidden,false);
});

test('all tool finder tasks have results and respect the recommended budget', async () => {
  const f=await fixture();
  const tasks=['local-ai','agent','code','app','media','writing','research','audio','meetings','transcription','literature','documents'];
  const covered = new Set();
  for (const task of tasks) for (const level of ['beginner','intermediate','advanced']) {
    f.level.change(level); f.task.change(task); f.budget.change('flexible');
    const recommendations=f.recommendations.children.filter(e=>e.tagName==='article');
    assert.ok(recommendations.length, `${task}/${level}`);
    recommendations.forEach(e=>covered.add(e.children.find(c=>c.tagName==='h3').textContent));
    f.budget.change('free');
    assert.ok(f.recommendations.children.length);
  }
  assert.deepEqual([...covered].sort(), rows.filter(t=>t.lifecycle !== 'archived').map(t=>t.name).sort());
});

test('comparison lists all approved tools and handles selecting the same tool', async () => {
  const f=await fixture();
  assert.equal(f['compare-a'].children.length, rows.length);
  assert.equal(f['compare-b'].children.length, rows.length);
  assert.ok(f.comparison.children.length>=3);
  f['compare-b'].change(f['compare-a'].value);
  assert.match(f.comparison.children[0].textContent,/different tools/);
});


test('approved partner link is optional, disclosed and does not replace official link', async () => {
  const partnerUrl = 'https://example.com/ref/test';
  const data = rows.map(t => t.id === 'ollama' ? {...t, affiliate_url: partnerUrl} : t);
  const f = await fixture(data);
  const getCard = el => el.children.find(c => c.children.some(x => x.tagName === 'h3' && x.textContent === 'Ollama'));
  for (const container of [f.cards, f.recommendations, f.comparison]) {
    const card = getCard(container);
    assert.ok(card);
    assert.ok(card.children.some(c => c.tagName === 'a' && c.href === data[0].url));
    const affiliate = card.children.find(c => c.className === 'affiliate-link');
    assert.ok(affiliate);
    assert.equal(affiliate.children[0].href, partnerUrl);
    assert.match(affiliate.children[0].rel, /sponsored/);
    assert.match(affiliate.children[1].textContent, /we may earn a commission/);
  }
  assert.equal(f.cards.children.length, rows.length);
  const direct = await fixture(rows.map(({affiliate_url, ...row}) => row));
  assert.ok(!direct.cards.children.some(c => c.children.some(x => x.className === 'affiliate-link')));
});

test('meeting and transcription finder distinguishes free plans and local setup', async () => {
  const f=await fixture();
  const names=()=>f.recommendations.children.filter(e=>e.tagName==='article').map(e=>e.children.find(c=>c.tagName==='h3').textContent);
  f.task.change('meetings'); f.budget.change('free');
  assert.deepEqual(names(), ['Otter.ai','Fathom','Fireflies.ai']);
  f.budget.change('flexible');
  assert.ok(names().includes('Krisp'));
  f.task.change('transcription'); f.level.change('intermediate'); f.budget.change('free');
  assert.ok(names().includes('OpenAI Whisper'));
  assert.ok(names().includes('Descript'));
  f.level.change('beginner');
  assert.ok(!names().includes('OpenAI Whisper'));
});

test('research workflow filters distinguish literature discovery and document analysis', async () => {
  const f=await fixture();
  const names=()=>f.recommendations.children.filter(e=>e.tagName==='article').map(e=>e.children.find(c=>c.tagName==='h3').textContent);
  f.task.change('literature'); f.budget.change('free');
  for (const name of ['Semantic Scholar','ResearchRabbit','Litmaps','Elicit','Consensus']) assert.ok(names().includes(name),name);
  assert.ok(!names().includes('Scite'));
  f.budget.change('flexible'); assert.ok(names().includes('Scite'));
  f.task.change('documents'); f.budget.change('free');
  assert.deepEqual(names(), ['Gemini Notebook (NotebookLM)','ChatGPT','Claude']);
});

test('archived tools stay discoverable for legacy migration but never recommended', async () => {
  const f=await fixture();
  f.task.change('agent'); f.level.change('advanced'); f.budget.change('flexible');
  const names=f.recommendations.children.filter(e=>e.tagName==='article').map(e=>e.children.find(c=>c.tagName==='h3').textContent);
  assert.ok(!names.includes('Flowise'));
  f.q.value='Flowise'; f.q.listeners.input();
  const card=f.cards.children.find(c=>c.children.some(x=>x.tagName==='h3'&&x.textContent==='Flowise'));
  assert.ok(card);
  assert.ok(card.children.some(c=>/Archived/.test(c.textContent)));
  assert.ok(f['compare-a'].children.some(o=>o.value==='flowise'));
});
