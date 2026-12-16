// Desktop screenshot check (NFR-16): opens every lesson in a headless Chromium (Chrome, or Edge on Windows), checks
// that it starts (the page names the lesson, says nothing like "Could not start", and throws no error and logs none
// to the console), and saves a screenshot of each, as it stands a few seconds in.
// It speaks the DevTools protocol over the browser's own WebSocket, so it needs no package beyond Node 22+.
//
//   node scripts/screenshots.mjs [--base <url>] [--out <dir>] [--browser <path>] [--only <id,id>] [--all]
//
// --storyboards also saves each lesson's storyboard sheets (?storyboard, one PNG per step) in <out>/storyboards/, for
// the chemistry review (FR-P12).
// A lesson with an electron density also gets a screenshot of each of its views, <id>-total.png and so on.
// --base is where the client is served (default http://localhost:4173, `vite preview`); --all includes the generated
// practice lessons (v-*), which share the authored lessons' code paths. Exits 1 if any lesson fails.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const WIDTH = 1280;
const HEIGHT = 800;
const START_LIMIT = 20_000; // ms for a lesson to say it has started
const SETTLE = 2_000; // ms of playback before the screenshot
const DENSITY = ['total', 'bonding', 'change']; // the density views, in the order the D key shows them
const DENSITY_SETTLE = 1_500; // ms for a view to be fetched and drawn
const HINTS = ['orbit', 'zoom', 'scrub', 'view', 'exercise']; // marked done, so the first-run card stays out of the way

const args = process.argv.slice(2);
const option = (name, fallback) => {
  const at = args.indexOf(`--${name}`);
  return at >= 0 ? args[at + 1] : fallback;
};
const base = option('base', 'http://localhost:4173').replace(/\/$/, '');
const out = option('out', 'screenshots');
const only = option('only', '')?.split(',').filter(Boolean) ?? [];
const all = args.includes('--all');
const boards = args.includes('--storyboards');
const browser = option('browser', process.env.BROWSER ?? (process.platform === 'win32'
  ? 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' : 'google-chrome'));

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** Start the browser headless and return its DevTools WebSocket address, read from the file it writes. */
async function launch() {
  const profile = mkdtempSync(join(tmpdir(), 'orgoxr-shots-'));
  // On a Linux runner there is no GPU: WebGL runs on SwiftShader, and CI's container needs no sandbox. Only this
  // project's own pages are opened.
  const linux = process.platform === 'linux' ? ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--no-sandbox'] : [];
  const child = spawn(browser, ['--headless=new', '--no-first-run', '--no-default-browser-check', '--remote-debugging-port=0',
    `--user-data-dir=${profile}`, `--window-size=${WIDTH},${HEIGHT}`, ...linux, 'about:blank'], { stdio: 'ignore' });
  const file = join(profile, 'DevToolsActivePort');
  for (let waited = 0; waited < 20_000; waited += 100) {
    if (existsSync(file)) {
      const [port, path] = readFileSync(file, 'utf8').split('\n');
      if (port && path) return { child, profile, url: `ws://127.0.0.1:${port.trim()}${path.trim()}` };
    }
    await sleep(100);
  }
  child.kill();
  throw new Error(`${browser} did not open a DevTools port`);
}

/** A DevTools connection: send(method, params, session) resolves with the result; on(event, handler) listens. */
async function connect(url) {
  const socket = new WebSocket(url);
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    socket.addEventListener('error', reject, { once: true });
  });
  let next = 0;
  const waiting = new Map();
  const handlers = new Map();
  socket.addEventListener('message', (event) => {
    const message = JSON.parse(event.data);
    if (message.id !== undefined) {
      const { resolve, reject } = waiting.get(message.id);
      waiting.delete(message.id);
      if (message.error) reject(new Error(`${message.error.message}`));
      else resolve(message.result);
    } else for (const handler of handlers.get(message.method) ?? []) handler(message.params);
  });
  return {
    send: (method, params = {}, sessionId = undefined) => new Promise((resolve, reject) => {
      const id = next++;
      waiting.set(id, { resolve, reject });
      socket.send(JSON.stringify({ id, method, params, sessionId }));
    }),
    on: (method, handler) => handlers.set(method, [...(handlers.get(method) ?? []), handler]),
    close: () => socket.close(),
  };
}

async function main() {
  const index = await fetch(`${base}/lessons/index.json`).then((response) => {
    if (!response.ok) throw new Error(`${base}/lessons/index.json: ${response.status}`);
    return response.json();
  });
  const lessons = index.filter(({ id }) => (only.length ? only.includes(id) : all || !id.startsWith('v-')));
  if (!lessons.length) throw new Error('no lessons to check');
  mkdirSync(out, { recursive: true });
  if (boards) mkdirSync(join(out, 'storyboards'), { recursive: true });

  const { child, profile, url } = await launch();
  const devtools = await connect(url);
  const failures = [];
  const drawn = []; // each lesson's last-frame draw calls and triangles
  try {
    const { targetId } = await devtools.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await devtools.send('Target.attachToTarget', { targetId, flatten: true });
    const send = (method, params) => devtools.send(method, params, sessionId);
    let errors = [];
    devtools.on('Runtime.exceptionThrown', ({ exceptionDetails }) =>
      errors.push(exceptionDetails.exception?.description ?? exceptionDetails.text));
    devtools.on('Runtime.consoleAPICalled', ({ type, args: values }) => {
      if (type === 'error') errors.push(values.map((value) => value.value ?? value.description ?? '').join(' '));
    });
    await send('Page.enable');
    await send('Page.bringToFront'); // a tab in the background gets no animation frames: the lesson would not play
    await send('Emulation.setFocusEmulationEnabled', { enabled: true });
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false });
    await send('Page.addScriptToEvaluateOnNewDocument',
      { source: `localStorage.setItem('orgoxr-hints-done', ${JSON.stringify(JSON.stringify(HINTS))});` });
    const read = async (expression) =>
      (await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.value;
    // two animation frames drawn by the lesson itself (not only the one a screenshot forces), or false after 5 s
    const FRAMES = `Promise.race([new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done(true)))),
      new Promise((done) => setTimeout(() => done(false), 5000))])`;

    for (const { id, title } of lessons) {
      errors = [];
      const started = Date.now();
      await send('Page.navigate', { url: `${base}/?lesson=${id}` });
      let subtitle = '';
      while (Date.now() - started < START_LIMIT) {
        await sleep(200);
        subtitle = (await read(`document.querySelector('#lesson-subtitle')?.textContent ?? ''`).catch(() => '')) ?? '';
        if (subtitle && !subtitle.startsWith('Loading')) break;
      }
      await sleep(SETTLE);
      const playing = await read(FRAMES);
      const shown = await read(`document.querySelector('#lesson-title')?.textContent ?? ''`);
      const stats = await read('window.__orgoxrStats?.() ?? null'); // the last frame's draw calls (NFR-04)
      if (stats) drawn.push({ id, ...stats });
      const { data } = await send('Page.captureScreenshot', { format: 'png' });
      writeFileSync(join(out, `${id}.png`), Buffer.from(data, 'base64'));
      // a lesson with an electron density: a screenshot of each view, as D goes round them (FR-D03)
      const density = await read(`fetch('lessons/${id}/density.json').then((r) => r.ok && r.json()).then((d) => !!d?.steps, () => false)`);
      if (density) { // half way along, where the change has something to show
        await read(`(() => { const bar = document.querySelector('#scrub'); bar.value = bar.max / 2;
          bar.dispatchEvent(new Event('input', { bubbles: true })); })()`);
      }
      for (const view of density ? DENSITY : []) {
        await read(`window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyD' }))`);
        await sleep(DENSITY_SETTLE); // the first fetches density.bin
        const { data: shot } = await send('Page.captureScreenshot', { format: 'png' });
        writeFileSync(join(out, `${id}-${view}.png`), Buffer.from(shot, 'base64'));
      }
      await sleep(200); // an error the last frames threw arrives before the verdict
      const problems = [];
      if (!playing) problems.push('drew no animation frame');
      if (!subtitle || subtitle.startsWith('Loading')) problems.push(`did not start within ${START_LIMIT / 1000} s`);
      if (subtitle.startsWith('Could not start')) problems.push(subtitle);
      if (shown !== title) problems.push(`title "${shown}", not "${title}"`);
      problems.push(...errors.map((error) => `error: ${error.split('\n')[0]}`));
      const seconds = ((Date.now() - started) / 1000).toFixed(1);
      if (boards && !problems.length) { // the lesson's storyboard: each step's sheet, as the page offers it to save
        await send('Page.navigate', { url: `${base}/?lesson=${id}&storyboard` });
        const sheets = await read(`new Promise((done) => {
          const until = Date.now() + ${START_LIMIT};
          const look = () => {
            if (document.querySelector('.storyboard[data-done]')) {
              done([...document.querySelectorAll('.storyboard a[download]')].map((a) => [a.download, a.href]));
            } else if (Date.now() > until) done(null);
            else setTimeout(look, 200);
          };
          look();
        })`);
        if (!sheets) problems.push('storyboard not drawn');
        for (const [name, href] of sheets ?? []) {
          writeFileSync(join(out, 'storyboards', name), Buffer.from(href.split(',')[1], 'base64'));
        }
      }
      if (problems.length) failures.push({ id, problems });
      const cost = stats ? `, ${stats.calls} draw calls, ${Math.round(stats.triangles / 1000)}k triangles` : '';
      console.log(`${problems.length ? 'FAIL' : 'ok  '} ${id} (${seconds} s${cost})${problems.length ? `: ${problems.join('; ')}` : ''}`);
    }
  } finally {
    const exited = new Promise((resolve) => child.once('exit', resolve));
    await devtools.send('Browser.close').catch(() => child.kill());
    devtools.close();
    await Promise.race([exited, sleep(5_000)]);
    try {
      rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 });
    } catch {
      console.warn(`could not remove the browser profile ${profile}`); // Windows may hold it a moment longer
    }
  }
  console.log(`${lessons.length - failures.length} of ${lessons.length} lessons started cleanly; screenshots in ${out}/`);
  if (drawn.length) {
    const calls = drawn.map((entry) => entry.calls).sort((a, b) => a - b);
    const most = drawn.reduce((top, entry) => (entry.calls > top.calls ? entry : top));
    console.log(`draw calls per frame: median ${calls[Math.floor(calls.length / 2)]}, most ${most.calls} (${most.id})`);
  }
  if (failures.length) process.exitCode = 1;
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
