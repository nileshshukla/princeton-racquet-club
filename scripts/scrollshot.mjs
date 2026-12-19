// Screenshot a page at several scroll positions in a real (headless) Chrome via
// the DevTools protocol, so scroll-driven animations are actually exercised.
//
//   node scripts/scrollshot.mjs /topspin/ /tmp/ts 1440 900 0 900 1800 2700
//   node scripts/scrollshot.mjs /topspin/ /tmp/ts-m 390 844 0 800        (true mobile viewport)
//
// Writes <prefix>-<y>.png for each scroll offset. Needs scripts/serve.sh running.
// Scrolls in small steps (like a user) and waits between steps so rAF/IO/scroll
// timelines update. Prints console errors.
import { spawn } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [path = "/", prefix = "/tmp/scrollshot", w = "1440", h = "900", ...ys] = process.argv.slice(2);
const offsets = ys.length ? ys.map(Number) : [0];
const PORT = process.env.PRC_PORT || "8765";
const url = `http://localhost:${PORT}/princeton-racquet-club${path}`;
const dbg = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn(
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--disable-gpu", "--hide-scrollbars", `--remote-debugging-port=${dbg}`,
   `--user-data-dir=${mkdtempSync(join(tmpdir(), "prc-cdp-"))}`, "about:blank"],
  { stdio: "ignore" },
);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let ws, id = 0;
const pending = new Map();
const send = (method, params = {}) =>
  new Promise((res, rej) => {
    const i = ++id;
    pending.set(i, { res, rej });
    ws.send(JSON.stringify({ id: i, method, params }));
  });

try {
  let target;
  for (let t = 0; t < 50 && !target; t++) {
    await sleep(200);
    try {
      const list = await (await fetch(`http://127.0.0.1:${dbg}/json/list`)).json();
      target = list.find((x) => x.type === "page");
    } catch {}
  }
  if (!target) throw new Error("chrome did not start");
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  ws.addEventListener("message", (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      m.error ? p.rej(new Error(m.error.message)) : p.res(m.result);
    } else if (m.method === "Runtime.exceptionThrown") {
      console.log("JS ERROR:", m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text);
    } else if (m.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(m.params.type)) {
      console.log(`console.${m.params.type}:`, m.params.args.map((a) => a.value ?? a.description).join(" "));
    }
  });
  await send("Runtime.enable");
  await send("Page.enable");
  const mobile = Number(w) < 600;
  await send("Emulation.setDeviceMetricsOverride", { width: Number(w), height: Number(h), deviceScaleFactor: 1, mobile });
  if (mobile) await send("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
  if (process.env.REDUCED) await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
  await send("Page.navigate", { url });
  await sleep(2500);
  let cur = 0;
  for (const y of offsets) {
    const step = y > cur ? 120 : -120;
    while (Math.abs(y - cur) > 120) {
      cur += step;
      await send("Runtime.evaluate", { expression: `window.scrollTo(0, ${cur})` });
      await sleep(40);
    }
    cur = y;
    await send("Runtime.evaluate", { expression: `window.scrollTo(0, ${y})` });
    await sleep(900);
    const shot = await send("Page.captureScreenshot", { format: "png" });
    const out = `${prefix}-${y}.png`;
    writeFileSync(out, Buffer.from(shot.data, "base64"));
    console.log(out);
  }
} catch (e) {
  console.error("scrollshot failed:", e.message);
  process.exitCode = 1;
} finally {
  try { ws?.close(); } catch {}
  chrome.kill();
}
