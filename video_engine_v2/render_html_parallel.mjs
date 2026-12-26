#!/usr/bin/env node
/**
 * Parallel Headless Chrome CDP 30fps HTML5 Canvas Renderer (v9 Evolution Engine).
 * Supports both 16:9 (1920x1080) long-form and 9:16 (1080x1920) Shorts.
 * Usage: node render_html_parallel.mjs <manifest.json> <timeline.json> <scenes.html> [workers=4] [width=1920] [height=1080]
 */
import fs from "node:fs";
import path from "node:path";
import { spawn, execSync } from "node:child_process";

const manifestPath = process.argv[2];
const timelinePath = process.argv[3];
const htmlPath = path.resolve(process.argv[4]);
const WORKERS = Math.max(1, parseInt(process.argv[5] || "4", 10));
const WIDTH = parseInt(process.argv[6] || "1920", 10);
const HEIGHT = parseInt(process.argv[7] || "1080", 10);

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
const timeline = JSON.parse(fs.readFileSync(timelinePath, "utf-8"));
const FPS = timeline.fps || 30;

function findChrome() {
  for (const bin of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) {
    try {
      const p = execSync("which " + bin, { stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
      if (p) return p;
    } catch {}
  }
  throw new Error("No Chrome binary found");
}

const CHROME_BIN = findChrome();

async function waitForChrome(port) {
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch("http://127.0.0.1:" + port + "/json/list");
      const tabs = await r.json();
      const page = tabs.find(t => t.type === "page" && t.webSocketDebuggerUrl && String(t.url || "").startsWith("file://")) || tabs.find(t => t.type === "page" && t.webSocketDebuggerUrl);
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 150));
  }
  throw new Error("Chrome CDP timeout on port " + port);
}

class CDP {
  constructor(url) {
    this.id = 0; this.pending = new Map();
    this.ws = new WebSocket(url);
    this.ready = new Promise((res, rej) => {
      this.ws.addEventListener("open", res);
      this.ws.addEventListener("error", rej);
    });
    this.ws.addEventListener("message", ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { res, rej } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        msg.error ? rej(new Error(JSON.stringify(msg.error))) : res(msg.result);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() { this.ws.close(); }
}

async function runWorker(workerIdx, items) {
  if (!items.length) return;
  const port = 9600 + workerIdx * 17 + Math.floor(Math.random() * 11);
  const chrome = spawn(CHROME_BIN, [
    "--headless=new", "--disable-gpu", "--no-sandbox", "--disable-dev-shm-usage",
    `--window-size=${WIDTH},${HEIGHT}`, "--allow-file-access-from-files",
    "--user-data-dir=/tmp/chrome_cdp_" + process.pid + "_" + workerIdx + "_" + port, "--remote-debugging-port=" + port, "file://" + htmlPath,
  ], { stdio: "ignore" });

  try {
    const wsUrl = await waitForChrome(port);
    const cdp = new CDP(wsUrl);
    await cdp.ready;
    await cdp.send("Runtime.enable");
    for (let w = 0; w < 150; w++) {
      const chk = await cdp.send("Runtime.evaluate", { expression: "typeof window.renderFrameJpeg === 'function'", returnByValue: true });
      if (chk?.result?.value === true) break;
      await new Promise(r => setTimeout(r, 100));
    }

    if (WIDTH !== 1920 || HEIGHT !== 1080) {
      await cdp.send("Runtime.evaluate", {
        expression: `(function(){ const c = document.getElementById("c"); c.width = ${WIDTH}; c.height = ${HEIGHT}; c.style.width = "${WIDTH}px"; c.style.height = "${HEIGHT}px"; })()`,
      });
    }

    // Pre-warm avatar image if outro scene is in this worker's queue
    if (items.some(it => it.scene === "v9_native_16x9_outro")) {
      await cdp.send("Runtime.evaluate", {
        expression: `new Promise(res => { const im = new Image(); im.onload = () => { _outroAvatarImg = im; res(true); }; im.onerror = () => res(false); im.src = "file:///workspace/daily-crypto-podcast-grokbot/assets/channel_character_assets/avatar.png"; })`,
        awaitPromise: true,
      });
    }

    for (const item of items) {
      if (fs.existsSync(item.out) && fs.statSync(item.out).size > 20000 && !process.env.FORCE_RERENDER) {
        continue;
      }
      const nFrames = Math.max(1, Math.round(item.dur * FPS));
      const ff = spawn("ffmpeg", [
        "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", String(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        item.out,
      ], { stdio: ["pipe", "inherit", "inherit"] });

      for (let f = 0; f < nFrames; f++) {
        const localT = f / FPS;
        const globalT = item.start + localT;
        const p = { ...item.params, shot_dur: item.dur, total_dur: timeline.total_dur, chapters: timeline.chapters };
        const expr = `window.renderFrameJpeg(${JSON.stringify(item.scene)}, ${localT.toFixed(4)}, ${globalT.toFixed(4)}, ${JSON.stringify(p)})`;
        const res = await cdp.send("Runtime.evaluate", { expression: expr, returnByValue: true });
        if (res.exceptionDetails) {
          throw new Error("JS error in " + item.scene + " (" + item.id + "): " + JSON.stringify(res.exceptionDetails));
        }
        const buf = Buffer.from(res.result.value, "base64");
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
      }
      ff.stdin.end();
      await new Promise((res, rej) => ff.on("close", code => code === 0 ? res() : rej(new Error("ffmpeg exit " + code))));
      console.log(`[W${workerIdx}] OK ${item.id} (${item.scene}, ${nFrames}f)`);
    }
    cdp.close();
  } finally {
    chrome.kill();
  }
}

// Round-robin split across workers for balanced load
const buckets = Array.from({ length: Math.min(WORKERS, Math.max(1, manifest.length)) }, () => []);
manifest.forEach((item, idx) => buckets[idx % buckets.length].push(item));

const t0 = Date.now();
await Promise.all(buckets.map((items, idx) => runWorker(idx, items)));
console.log(`All ${manifest.length} HTML5 Canvas scenes rendered in ${((Date.now() - t0) / 1000).toFixed(1)}s using ${buckets.length} workers.`);
