import puppeteer from "puppeteer-core";
import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";
import fs from "node:fs";
const cases = [
  ["Hacker News", "https://news.ycombinator.com/", "comments?"],
  ["Wikipedia", "https://en.wikipedia.org/wiki/Web_browser", "world wide web"],
  ["React", "https://react.dev/", "component"],
  ["GitHub", "https://github.com/microsoft/playwright", "browser"],
  [
    "MDN",
    "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Introduction",
    "javascript",
  ],
  ["BBC", "https://www.bbc.com/news", "news"],
  ["Next.js", "https://nextjs.org/docs", "router"],
  ["Python", "https://docs.python.org/3/tutorial/introduction.html", "numbers"],
  ["Apple", "https://www.apple.com/", "iphone"],
  ["Cloudflare", "https://blog.cloudflare.com/", "cloudflare"],
  ["Svelte", "https://svelte.dev/", "framework|compiler|component"],
  ["Mozilla", "https://www.mozilla.org/en-US/firefox/new/", "firefox"],
  ["TodoMVC", "https://todomvc.com/examples/react/dist/", "todos"],
  ["NASA", "https://www.nasa.gov/", "nasa"],
  ["Rust", "https://doc.rust-lang.org/book/", "programming language"],
];
const engines = {
  Lightpanda: ["./lp", "serve", "--port", "9222"],
  Blood: [
    "./package/bin/blood-browser",
    "--remote-debugging-port=9222",
    "about:blank",
  ],
  Chromium: [
    "./chrome-headless-shell-linux64/chrome-headless-shell",
    "--disable-gpu",
    "--remote-debugging-port=9222",
    "about:blank",
  ],
};
function mem(pid) {
  let kb = 0;
  for (const id of fs.readdirSync("/proc").filter((s) => /^\d+$/.test(s)))
    try {
      if (
        +fs
          .readFileSync("/proc/" + id + "/stat", "utf8")
          .split(") ")[1]
          .split(" ")[2] !== pid
      )
        continue;
      kb += Number(
        fs
          .readFileSync("/proc/" + id + "/smaps_rollup", "utf8")
          .match(/^Pss:\s+(\d+)/m)[1],
      );
    } catch {}
  return Math.round(kb / 102.4) / 10;
}
async function trial(name, [site, url, pattern], round) {
  const [cmd, ...args] = engines[name],
    dir = fs.mkdtempSync("/tmp/live-");
  if (name === "Chromium") args.push("--user-data-dir=" + dir);
  const proc = spawn(cmd, args, {
    detached: true,
    stdio: "ignore",
    env: { ...process.env, LIGHTPANDA_DISABLE_TELEMETRY: "true" },
  });
  const row = { site, url, name, round };
  let b;
  const kill = () => {
    try {
      process.kill(-proc.pid, "SIGKILL");
    } catch {}
  };
  const timer = setTimeout(kill, 23000);
  try {
    for (let i = 0; i < 80; i++) {
      try {
        const res = await fetch("http://127.0.0.1:9222/json/version", {
          signal: AbortSignal.timeout(500),
        });
        if (res.ok) break;
      } catch {}
      await sleep(40);
    }
    b = await puppeteer.connect({
      browserURL: "http://127.0.0.1:9222",
      defaultViewport: { width: 1280, height: 800 },
      protocolTimeout: 16000,
    });
    const page = await b.newPage();
    const start = performance.now();
    const response = await page.goto(url, {
      waitUntil: "load",
      timeout: 12000,
    });
    row.status = response?.status() ?? null;
    const read = () =>
      page.evaluate(() => ({
        title: document.title,
        text: document.body?.innerText || "",
        links: document.links.length,
      }));
    const first = await read();
    row.ms = Math.round(performance.now() - start);
    row.firstChars = first.text.length;
    const check = (t) =>
      t.length >= (site === "TodoMVC" ? 5 : 200) &&
      new RegExp(pattern, "i").test(t) &&
      !/just a moment|verify you are human|access denied|unusual traffic/i.test(
        t.slice(0, 300),
      );
    row.firstOK = check(first.text);
    await sleep(1000);
    const end = await read();
    row.title = end.title;
    row.chars = end.text.length;
    row.links = end.links;
    row.pss = mem(proc.pid);
    row.ok = check(end.text) && (!row.status || row.status < 400);
    row.words = end.text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
    if (site === "TodoMVC") {
      await page.waitForSelector("input", { timeout: 1500 });
      await page.type("input", "test item");
      await page.keyboard.press("Enter");
      await sleep(300);
      row.action = (await read()).text.includes("test item");
    }
  } catch (e) {
    row.error = e.message.slice(0, 200);
    row.ok = false;
  } finally {
    clearTimeout(timer);
    b?.disconnect();
    kill();
    await sleep(60);
    fs.rmSync(dir, { recursive: true, force: true, maxRetries: 3 });
  }
  fs.appendFileSync("live-data.jsonl", JSON.stringify(row) + "\n");
  delete row.words;
  console.log(JSON.stringify(row));
}
const keys = Object.keys(engines);
for (let r = 0; r < 3; r++)
  for (let i = 0; i < cases.length; i++)
    for (let j = 0; j < 3; j++) await trial(keys[(i + r + j) % 3], cases[i], r);
