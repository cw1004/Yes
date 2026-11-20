// headless Chromium 으로 render.html 을 열어 시점별 PNG 를 저장한다.
// 웹 서버 없이 요청을 가로채 로컬 폴더의 파일을 돌려준다.
// 사용: node render.mjs <파일 폴더> <출력 폴더>
import { chromium } from 'playwright';
import { readFile } from 'node:fs/promises';
import path from 'node:path';

const [root, out] = process.argv.slice(2);
const base = 'http://vc100.local';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const shots = [
  ['assembly_iso', 'view=iso'],
  ['assembly_bottom', 'view=bottom'],
  ['exploded', 'view=exploded&w=1800&h=1300'],
  ['section', 'view=section'],
  ['section_zoom', 'view=section_zoom'],
  ...['base', 'wick_a', 'wick_b', 'wick_c', 'lid', 'pinch_off', 'solder', 'fin_stack']
    .map(k => [`part_${k}`, `view=iso&part=${k}&w=1000&h=800`]),
];
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1800, height: 1300 } });
await page.route(`${base}/**`, async route => {
  const rel = decodeURIComponent(new URL(route.request().url()).pathname);
  const file = path.join(root, rel);
  if (!file.startsWith(path.resolve(root))) return route.abort();
  try {
    route.fulfill({ body: await readFile(file), contentType: TYPES[path.extname(file)] || 'application/octet-stream' });
  } catch { route.fulfill({ status: 404, body: 'not found' }); }
});
page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
page.on('pageerror', e => console.error('pageerror:', e.message));
for (const [name, query] of shots) {
  await page.goto(`${base}/render.html?${query}`);
  await page.waitForSelector('body[data-done="1"]', { timeout: 120000 });
  const el = await page.$('#wrap');
  await el.screenshot({ path: `${out}/${name}.png` });
  console.log('saved', name);
}
await browser.close();
