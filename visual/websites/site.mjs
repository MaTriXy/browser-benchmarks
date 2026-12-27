import puppeteer from "puppeteer-core";
import fs from "node:fs";
import { createHash } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";
const [site, id] = process.argv.slice(2);
const url = JSON.parse(fs.readFileSync("websites/sites.json", "utf8"))[site];
const meta = { url };
const report = (x) => console.log(JSON.stringify(x));
try {
  const b = await puppeteer.connect({
    browserURL: "http://127.0.0.1:9222",
    defaultViewport: null,
    protocolTimeout: 20000,
  });
  const p = await b.newPage();
  await p.setViewport({ width: 1280, height: 800, deviceScaleFactor: 1 });
  const start = performance.now();
  try {
    const response = await p.goto(url, {
      waitUntil: "domcontentloaded",
      timeout: 12000,
    });
    meta.status = response?.status() ?? null;
    meta.domMs = Math.round(performance.now() - start);
  } catch (e) {
    meta.navigation = e.name;
  }
  await sleep(2000);
  Object.assign(
    meta,
    await p.evaluate(() => {
      const text = document.body?.innerText || "";
      return {
        title: document.title.slice(0, 120),
        host: location.hostname,
        chars: text.length,
        links: document.links.length,
        hebrew: (text.match(/[א-ת]/g) || []).length,
        images: document.images.length,
        decoded: Array.from(document.images).filter((i) => i.naturalWidth > 0)
          .length,
        wall: /verify you are human|access denied|just a moment|before you continue|are you a robot|enable javascript and cookies/i.test(
          text.slice(0, 800),
        ),
        consent: /consent|accept all|allow all|agree to all|קבל הכל/i.test(
          text.slice(0, 1500),
        ),
      };
    }),
  );
  meta.readMs = Math.round(performance.now() - start);
  report({ ...meta, phase: "ready" });
  await new Promise((resolve) => process.stdin.once("data", resolve));
  const t = performance.now();
  const bytes = Buffer.from(
    await p.screenshot({ type: "png", captureBeyondViewport: false }),
  );
  const ms = performance.now() - t;
  fs.writeFileSync("websites/shots/" + id + ".png", bytes);
  report({
    phase: "done",
    ms,
    bytes: bytes.length,
    digest: createHash("sha256").update(bytes).digest("hex"),
    dimensions: [bytes.readUInt32BE(16), bytes.readUInt32BE(20)],
  });
  await new Promise((resolve) => process.stdin.once("data", resolve));
  await b.disconnect();
  process.exit(0);
} catch (e) {
  report({ ...meta, error: e.message.split("?")[0].slice(0, 180) });
  process.exit(1);
}
