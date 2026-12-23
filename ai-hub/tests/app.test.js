// 실제 AI 서버 대신 가짜 응답을 써서 앱 흐름을 확인합니다.
const http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const { chromium } = require('playwright');
const root = path.join(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' };

(async () => {
  const server = http.createServer((q, r) => {
    const f = path.join(root, q.url === '/' ? 'index.html' : q.url);
    if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': types[path.extname(f)] }); r.end(fs.readFileSync(f));
  }).listen(0);
  const base = `http://localhost:${server.address().port}/`;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));

  const calls = [];
  let mode = 'ok';
  const reply = (route, status, body) => route.fulfill({ status, headers: cors, json: body });
  await ctx.route(u => u.hostname !== 'localhost', async route => {
    const req = route.request();
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: cors });
    const body = req.postDataJSON(), url = req.url(), synth = JSON.stringify(body).includes('여러 AI의 답변');
    calls.push({ url, headers: req.headers(), body, synth });
    if (mode === 'hang') return;
    if (url.includes('googleapis')) {
      if (mode === 'quota') return reply(route, 429, { error: { message: 'Quota exceeded' } });
      return reply(route, 200, { candidates: [{ content: { parts: [{ text: '숨은 생각', thought: true },
        { text: synth ? '## 결론\n**통합** 결과\n\n| 항목 | 값 |\n|---|---|\n| 가 | 1 |' : '<img src=x onerror="window.hacked=1">\n1. 하나\n2. 둘' }] }, finishReason: 'STOP' }] });
    }
    return reply(route, 200, { choices: [{ message: { content: synth ? '대체 통합' : '- 답변 `x<y`' }, finish_reason: 'stop' }] });
  });
  const status = t => page.waitForFunction(t => document.getElementById('status').textContent.includes(t), t);
  const ask = async () => { calls.length = 0; await page.fill('#prompt', '질문입니다'); await page.click('#run'); };

  await page.goto(base);
  assert(await page.isVisible('#settings'), '키가 없으면 설정이 열린다');
  await page.click('#settingsBtn'); assert(!await page.isVisible('#settings'), '한 번에 닫힌다');
  await ask(); assert(await page.isVisible('#settings')); assert.equal(calls.length, 0, '키 없이 호출하지 않는다');

  await page.fill('#geminiKey', 'G'); await page.click('#settings button[type=submit]');
  await ask(); await status('다른 AI 키도'); assert.equal(calls.length, 1, '답변 1개면 통합 호출 생략');

  await page.click('#settingsBtn'); await page.fill('#groqKey', 'Q'); await page.fill('#openrouterKey', 'O');
  await page.click('#settings button[type=submit]');
  await ask(); await status('AI 3개');
  assert.deepEqual(calls.map(c => c.url).sort(), [
    'https://api.groq.com/openai/v1/chat/completions',
    'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent',
    'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent',
    'https://openrouter.ai/api/v1/chat/completions'].sort());
  assert.equal(calls.find(c => c.url.includes('googleapis')).headers['x-goog-api-key'], 'G');
  assert.equal(calls.find(c => c.url.includes('groq')).headers.authorization, 'Bearer Q');
  assert.equal(await page.locator('#synthesis strong').innerText(), '통합');
  assert.equal(await page.locator('#synthesis td').count(), 2);
  assert.equal(await page.evaluate(() => window.hacked), undefined, 'AI 답변의 HTML은 실행되지 않는다');
  assert.equal(await page.locator('#results img').count(), 0);
  assert(!(await page.innerText('#results')).includes('숨은 생각'));
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), '휴대폰에서 가로 스크롤 없음');
  if (process.env.SHOT) await page.screenshot({ path: process.env.SHOT, fullPage: true });

  mode = 'quota'; await ask(); await status('AI 2개');
  assert((await page.innerText('#results')).includes('무료 사용 한도'));
  assert.equal(await page.innerText('#synthesis .answer'), '대체 통합', 'Gemini 실패 시 다른 AI가 통합');

  mode = 'hang'; await ask(); await page.click('#stop'); await status('중지');
  assert(await page.isEnabled('#run'));

  await page.reload(); assert.equal(await page.inputValue('#groqKey'), 'Q', '키 유지');
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.waitForFunction(() => navigator.serviceWorker.controller);
  server.close(); server.closeAllConnections();
  await page.reload(); assert.equal(await page.innerText('h1'), 'AI 통합 허브', '오프라인에서도 화면이 열린다');

  page.on('dialog', d => d.accept());
  await page.click('#settingsBtn'); await page.click('#deleteKeys');
  assert.equal(await page.evaluate(() => localStorage.getItem('geminiKey')), null);
  assert.deepEqual(errors, []);
  await browser.close();
  console.log('모든 테스트 통과');
})().catch(e => { console.error(e); process.exit(1); });
