#!/usr/bin/env node
/**
 * Opt-in Cycle 11 (v2.11) evolution-template renderer (loads scenes_evolution_v11.html). Copy of render_html_v2.mjs; production renderer untouched.
 * Works identically on local Linux boxes and GitHub Actions Ubuntu runners.
 *
 * Usage:
 *   node render_html_v2.mjs <manifest.json> <timeline.json> [sprite_dir]
 */
import fs from "node:fs";
import path from "node:path";
import { spawn, execSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const manifestPath = process.argv[2];
const timelinePath = process.argv[3];
const spriteDir = process.argv[4] || path.resolve(__dirname, "../assets/vtuber_v2");

if (!manifestPath || !timelinePath) {
  console.error("Usage: node render_html_v2.mjs <manifest.json> <timeline.json> [sprite_dir]");
  process.exit(1);
}

const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
const timeline = JSON.parse(fs.readFileSync(timelinePath, "utf-8"));
const FPS = timeline.fps || 30;
const PORT = 9420 + Math.floor(Math.random() * 400);
const htmlPath = path.resolve(__dirname, "scenes_evolution_v11.html");

function findChrome() {
  if (process.env.CHROME_BIN && fs.existsSync(process.env.CHROME_BIN)) return process.env.CHROME_BIN;
  for (const bin of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) {
    try {
      const p = execSync("which " + bin, { stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
      if (p) return p;
    } catch {}
  }
  throw new Error("No Chrome/Chromium binary found. Set CHROME_BIN or install google-chrome/chromium.");
}

const chromeBin = findChrome();
const userDir = fs.mkdtempSync("/tmp/c11-chrome-");

// Remove leftover profiles from earlier renders, without touching parallel workers.
function cleanStaleChromeDirs() {
  const active = new Set([userDir]);
  try {
    for (const pid of fs.readdirSync("/proc")) {
      if (!/^\d+$/.test(pid)) continue;
      try {
        const cmd = fs.readFileSync("/proc/" + pid + "/cmdline", "utf8");
        for (const arg of cmd.split("\0")) {
          if (arg.startsWith("--user-data-dir=/tmp/c11-chrome-")) {
            active.add(arg.slice("--user-data-dir=".length));
          }
        }
      } catch {}
    }
    for (const name of fs.readdirSync("/tmp")) {
      if (!/^c11-chrome-[A-Za-z0-9]+$/.test(name)) continue;
      const dir = path.join("/tmp", name);
      if (active.has(dir)) continue;
      try {
        const st = fs.lstatSync(dir);
        // Parallel renderers create a profile immediately before launching Chrome.
        if (Date.now() - st.mtimeMs < 120000) continue;
        if (st.isDirectory()) fs.rmSync(dir, { recursive: true, force: true, maxRetries: 3, retryDelay: 100 });
      } catch (err) {
        console.warn("Could not remove stale Chrome profile:", dir, err.message);
      }
    }
  } catch (err) {
    console.warn("Could not scan stale Chrome profiles:", err.message);
  }
}
cleanStaleChromeDirs();

const chrome = spawn(chromeBin, [
  "--user-data-dir=" + userDir,
  "--headless=new",
  "--disable-gpu",
  "--no-sandbox",
  "--disable-dev-shm-usage",
  "--window-size=1920,1080",
  "--allow-file-access-from-files",
  "--remote-debugging-port=" + PORT,
  "file://" + htmlPath,
], { stdio: "ignore", detached: true });

let cleanupPromise = null;
const activeEncoders = new Set();

function signalChrome(signal) {
  if (!chrome.pid) return;
  try { process.kill(-chrome.pid, signal); }
  catch {
    try { chrome.kill(signal); } catch {}
  }
}

function removeOwnProfile() {
  fs.rmSync(userDir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 });
}

function cleanup() {
  if (cleanupPromise) return cleanupPromise;
  cleanupPromise = (async () => {
    for (const ff of activeEncoders) {
      try { ff.kill("SIGKILL"); } catch {}
    }
    const exited = chrome.exitCode !== null || chrome.signalCode !== null || !chrome.pid
      ? Promise.resolve()
      : new Promise(resolve => chrome.once("exit", resolve));
    signalChrome("SIGTERM");
    await Promise.race([exited, new Promise(resolve => setTimeout(resolve, 1500))]);
    signalChrome("SIGKILL");
    await Promise.race([exited, new Promise(resolve => setTimeout(resolve, 1000))]);
    removeOwnProfile();
  })();
  return cleanupPromise;
}

chrome.on("error", err => {
  console.error("Chrome failed:", err);
  cleanup().finally(() => process.exit(1));
});
process.on("exit", () => {
  signalChrome("SIGKILL");
  try { removeOwnProfile(); } catch (err) { console.error("Chrome profile cleanup failed:", err.message); }
});
for (const [signal, code] of [["SIGINT", 130], ["SIGTERM", 143], ["SIGHUP", 129]]) {
  process.on(signal, () => {
    cleanup().catch(err => console.error(err)).finally(() => process.exit(code));
  });
}

async function waitForChrome() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch("http://127.0.0.1:" + PORT + "/json/list");
      const tabs = await r.json();
      const page = tabs.find(t => t.type === "page" && t.webSocketDebuggerUrl);
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 150));
  }
  throw new Error("Chrome CDP timeout on port " + PORT);
}

class CDP {
  constructor(url) {
    this.id = 0;
    this.pending = new Map();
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
        if (msg.error) rej(new Error(JSON.stringify(msg.error)));
        else res(msg.result);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((res, rej) => this.pending.set(id, { res, rej }));
  }
  close() { try { this.ws.close(); } catch {} }
}

async function run() {
  const wsUrl = await waitForChrome();
  const cdp = new CDP(wsUrl);
  await cdp.ready;
  await cdp.send("Runtime.evaluate",{expression:"document.fonts.ready.then(()=>document.fonts.load(\"800 48px 'Noto Sans CJK TC'\",\"比特幣\")).then(()=>true)",awaitPromise:true});

  const spriteUrl = "file://" + path.resolve(spriteDir);
  await cdp.send("Runtime.evaluate", {
    expression:
      "window.SPRITE_BASE_URL = " + JSON.stringify(spriteUrl) + ";" +
      "window.TIMELINE = " + JSON.stringify(timeline) + ";" +
      "window.initEngine ? window.initEngine() : Promise.resolve();",
    awaitPromise: true,
  });

  for (const job of manifest) {
    if (job.params && job.params.photo_url) {
      await cdp.send("Runtime.evaluate", {
        expression: "window.preloadImage ? window.preloadImage(" + JSON.stringify(job.params.photo_url) + ") : Promise.resolve()",
        awaitPromise: true,
      });
    }
    const totalFrames = Math.max(1, Math.round(job.dur * FPS));
    const ff = process.env.C10_PREVIEW_FRAMES ? null : spawn("ffmpeg", [
      "-y", "-v", "error", "-f", "image2pipe", "-vcodec", "mjpeg", "-r", String(FPS), "-i", "-",
      "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
      job.out,
    ], { stdio: ["pipe", "ignore", "inherit"] });
    if (ff) {
      activeEncoders.add(ff);
      ff.on("close", () => activeEncoders.delete(ff));
    }

    const previewFrames = process.env.C10_PREVIEW_FRAMES
      ? process.env.C10_PREVIEW_FRAMES.split(",").map(x => Math.min(totalFrames - 1, Math.max(0, Math.round(Number(x) * (totalFrames - 1)))))
      : null;
    const frameList = previewFrames || Array.from({length: totalFrames}, (_, i) => i);
    for (const f of frameList) {
      const localT = f / FPS;
      const globalT = (job.start || 0) + localT;
      if (job.params && (job.params.media_frames || job.params.host_frames)) {
        const urls = [];
        for (const mf of [job.params.media_frames, job.params.host_frames]) {
          if (!mf) { urls.push(null); continue; }
          if (f >= mf.count) throw new Error("Media would loop or run out: " + job.id);
          urls.push("file://" + path.join(mf.dir, String(f + 1).padStart(5, "0") + ".jpg"));
        }
        const loaded = await cdp.send("Runtime.evaluate", {expression:"window.setFrameMediaPair("+JSON.stringify(urls[0])+","+JSON.stringify(urls[1])+")",awaitPromise:true,returnByValue:true});
        if (loaded.exceptionDetails || loaded.result?.exceptionDetails) throw new Error("Frame load failed: "+JSON.stringify(urls));
      }
      const expr = "window.renderFrameJpeg(" +
        JSON.stringify(job.scene) + "," +
        localT.toFixed(4) + "," +
        globalT.toFixed(4) + "," +
        JSON.stringify(job.params || {}) + ")";
      const res = await cdp.send("Runtime.evaluate", { expression: expr, returnByValue: true });
      const b64 = res.result && res.result.value;
      if (res.exceptionDetails || !b64) throw new Error("Render failed on " + job.scene + " f=" + f + ": " + JSON.stringify(res.exceptionDetails || res));
      const buf = Buffer.from(b64, "base64");
      if (previewFrames) {
        fs.writeFileSync(job.out.replace(/\.mp4$/, "") + "_f" + String(f).padStart(5, "0") + ".jpg", buf);
        continue;
      }
      if (!ff.stdin.write(buf)) {
        await new Promise(r => ff.stdin.once("drain", r));
      }
    }
    if (ff) {
      ff.stdin.end();
      await new Promise((res, rej) => ff.on("close", code => code === 0 ? res() : rej(new Error("ffmpeg exit " + code))));
    }
    if (process.env.C10_AUDIT_DIR) {
      const audit = await cdp.send("Runtime.evaluate", {expression:"JSON.stringify(window.C10_AUDIT || {})",returnByValue:true});
      fs.mkdirSync(process.env.C10_AUDIT_DIR,{recursive:true});
      fs.writeFileSync(path.join(process.env.C10_AUDIT_DIR,job.id+".json"),audit.result.value);
      await cdp.send("Runtime.evaluate",{expression:"window.C10_AUDIT={texts:0,violations:[],fonts:{}}"});
    }
    console.log("Rendered 30fps:", job.scene, "->", path.basename(job.out), totalFrames + "f");
  }
  cdp.close();
}

run().then(
  async () => {
    try { await cleanup(); process.exit(0); }
    catch (err) { console.error(err); process.exit(1); }
  },
  async err => {
    console.error(err);
    try { await cleanup(); } catch (cleanupErr) { console.error(cleanupErr); }
    process.exit(1);
  }
);
