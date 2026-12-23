// Pictures of web pages with the installed Chrome or Edge, without any extra package (Node 22).
//   node scripts/page_shots.mjs jobs.json
// jobs.json: {"width": 1400, "scale": 2, "jobs": [{"url": "...", "out": "x.png", "wait": ["text on the page", ...],
//   "click": ["text of a button", ...], "css": "rules added to the page", "clip": {"from": "heading", "to": "heading"}, "pdf": false}]}
// "clip" cuts from the top of the first element with the text `from` to the top of the one with the text `to`.
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";

const spec = JSON.parse(readFileSync(process.argv[2], "utf8"));
const browser = [
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
].find(existsSync);
if (!browser) throw new Error("no Chrome or Edge found");
const port = 9300 + Math.floor(Math.random() * 500);
const home = mkdtempSync(join(tmpdir(), "shots-"));
const proc = spawn(browser, ["--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${home}`, "--no-first-run", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function target() {
  for (let i = 0; i < 100; i++) {
    try {
      return await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" })).json();
    } catch {
      await sleep(100);
    }
  }
  throw new Error("the browser did not start");
}

async function open() {
  const t = await target();
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let n = 0;
  const waiting = new Map();
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && waiting.has(d.id)) {
      const [ok, no] = waiting.get(d.id);
      waiting.delete(d.id);
      d.error ? no(new Error(JSON.stringify(d.error))) : ok(d.result);
    }
  };
  const send = (method, params = {}) => new Promise((ok, no) => { waiting.set(++n, [ok, no]); ws.send(JSON.stringify({ id: n, method, params })); });
  const run = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  return { send, run, close: () => ws.close() };
}

const until = async (p, expression, what, seconds = 40) => {
  for (let i = 0; i < seconds * 5; i++) {
    if (await p.run(expression)) return;
    await sleep(200);
  }
  throw new Error(`waited ${seconds} s for ${what}`);
};
const has = (text) => `document.body && document.body.innerText.includes(${JSON.stringify(text)})`;
// Streamlit shows a running mark while it works; no mark and no skeleton for a moment = done
const quiet = `!document.querySelector('[data-testid="stStatusWidget"], [data-testid="stSkeleton"]')`;

async function shoot(job) {
  const p = await open();
  const width = job.width ?? spec.width ?? 1400;
  const size = (height) => p.send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: job.scale ?? spec.scale ?? 2, mobile: false });
  await p.send("Page.enable");
  await size(job.height ?? 1000);
  await p.send("Page.navigate", { url: job.url });
  for (const w of job.wait ?? []) await until(p, has(w), `"${w}" at ${job.url}`);
  for (const c of job.click ?? []) {
    await until(p, quiet, "a quiet page");
    const done = await p.run(`(() => { const b = [...document.querySelectorAll('button, summary')].find(x => x.innerText.trim().startsWith(${JSON.stringify(c)})); if (b) b.click(); return !!b; })()`);
    if (!done) throw new Error(`no button "${c}" at ${job.url}`);
    await sleep(1500);
  }
  if (job.css) {
    await p.run(`(() => { const e = document.createElement('style'); e.textContent = ${JSON.stringify(job.css)}; document.head.append(e); dispatchEvent(new Event('resize')); return true; })()`);
    await sleep(800);
  }
  if (job.streamlit) {
    await until(p, quiet, "a quiet page");
    // the page scrolls inside a box: open it to its full height, so that every chart is drawn
    const h = await p.run(`(() => { const m = document.querySelector('[data-testid="stMain"]'); return m ? Math.ceil(m.scrollHeight) + 40 : 1000; })()`);
    if (h > (job.height ?? 1000)) {
      await size(Math.min(h, 12000));
      await sleep(1200);
    }
    await until(p, quiet, "a quiet page");
  }
  await p.run("document.fonts.ready.then(() => true)");
  await sleep(job.pause ?? 500);
  mkdirSync(dirname(job.out), { recursive: true });
  if (job.pdf) {
    const r = await p.send("Page.printToPDF", { printBackground: true, preferCSSPageSize: true });
    writeFileSync(job.out, Buffer.from(r.data, "base64"));
  } else {
    let clip;
    if (job.selector) {
      clip = await p.run(`(() => { const r = document.querySelector(${JSON.stringify(job.selector)}).getBoundingClientRect(); return {x: r.x + scrollX, y: r.y + scrollY, width: r.width, height: r.height, scale: 1}; })()`);
    } else if (job.clip) {
      clip = await p.run(`(() => {
        const main = document.querySelector('[data-testid="stMainBlockContainer"]') ?? document.body;
        const box = main.getBoundingClientRect();
        const at = (t) => { const e = [...main.querySelectorAll('h1,h2,h3,p,div.past,p.big,div.stat')].find(x => x.innerText.trim().startsWith(t)); if (!e) throw new Error('not on the page: ' + t); return e.getBoundingClientRect(); };
        const c = ${JSON.stringify(job.clip)};
        const top = c.from ? at(c.from).top - (c.above ?? 12) : box.top;
        const bottom = c.to ? at(c.to).top - (c.below ?? 12) : box.bottom;
        const cut = c.trim ?? 30;
        return { x: Math.max(0, box.left + cut), y: top, width: box.width - 2 * cut, height: bottom - top, scale: 1 };
      })()`);
    }
    const r = await p.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, ...(clip ? { clip } : {}) });
    writeFileSync(job.out, Buffer.from(r.data, "base64"));
  }
  if (job.text) writeFileSync(job.text, await p.run("(document.querySelector('[data-testid=\"stMain\"]') ?? document.body).innerText"));
  if (job.check) console.log(job.out, JSON.stringify(await p.run(job.check)));
  p.close();
  return job.out;
}

let bad = 0;
try {
  const queue = [...spec.jobs];
  const worker = async () => {
    while (queue.length) {
      const job = queue.shift();
      try {
        console.log("ok ", await shoot(job));
      } catch (e) {
        bad++;
        console.log("BAD", job.out, String(e.message ?? e).split("\n")[0]);
      }
    }
  };
  await Promise.all(Array.from({ length: spec.parallel ?? 3 }, worker));
} finally {
  proc.kill();
  await sleep(500);
  try { rmSync(home, { recursive: true, force: true }); } catch {}
}
process.exit(bad ? 1 : 0);
