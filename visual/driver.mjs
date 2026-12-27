import puppeteer from "puppeteer-core";
import fs from "node:fs";
import { createHash } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";
const [w, h, n] = process.argv.slice(2, 5).map(Number),
  id = process.argv[5];
const report = (x) => console.log(JSON.stringify(x));
try {
  const b = await puppeteer.connect({
    browserURL: "http://127.0.0.1:9222",
    defaultViewport: null,
    protocolTimeout: 20000,
  });
  const http = await import("node:http");
  const pages = [];
  const html = fs
    .readFileSync("fixture.html", "utf8")
    .replace(
      "FONTDATA",
      fs.readFileSync("barlow-latin-700-normal.woff2", "base64"),
    )
    .replace("PNGDATA", fs.readFileSync("tiles.png", "base64"));
  const viaHTTP = process.env.VIA_HTTP === "1";
  if (viaHTTP) {
    const server = http.createServer((req, res) => {
      res.setHeader("Content-Type", "text/html");
      res.end(html);
    });
    await new Promise((resolve) => server.listen(8888, "127.0.0.1", resolve));
  }
  for (let i = 0; i < n; i++) {
    const p = await b.newPage();
    await p.setViewport({ width: w, height: h, deviceScaleFactor: 1 });
    if (viaHTTP)
      await p.goto("http://127.0.0.1:8888/", {
        waitUntil: "load",
        timeout: 10000,
      });
    else await p.setContent(html, { waitUntil: "load", timeout: 10000 });
    pages.push(p);
  }
  await sleep(450);
  const p = pages.at(-1);
  const probes = await p.evaluate(() => ({
    ...window.probe,
    viewport: [innerWidth, innerHeight],
    png: document.images[0].naturalWidth,
    grid: Array.from(document.querySelectorAll("i"), (i) =>
      Math.round(i.getBoundingClientRect().width),
    ),
    font: document.fonts?.check("32px Barlow") ?? null,
  }));
  report({ phase: "ready", probes, pages: pages.length });
  await new Promise((resolve) => process.stdin.once("data", resolve));
  const t = performance.now();
  const bytes = Buffer.from(
    await p.screenshot({ type: "png", captureBeyondViewport: false }),
  );
  const ms = performance.now() - t;
  fs.writeFileSync("shots/" + id + ".png", bytes);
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
  report({ error: e.message.slice(0, 220) });
  process.exit(1);
}
