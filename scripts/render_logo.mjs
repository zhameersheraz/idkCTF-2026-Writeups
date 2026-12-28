// Render the idkthectf.svg flag tile to PNGs for the site mark and icons.
// Usage: node scripts/render_logo.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const playwrightModule = process.env.PLAYWRIGHT_MODULE
  || "file:///C:/Users/ASUS/AppData/Local/npm-cache/_npx/e41f203b7505f1fb/node_modules/playwright/index.mjs";
const { chromium } = await import(playwrightModule);

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const svg = fs.readFileSync(path.join(ROOT, "assets", "idkthectf.svg"), "utf8");

// tile only: viewBox="20 26 60 60"
const tile = svg
  .replace(/width="502" height="120"/, 'width="384" height="384"')
  .replace(/viewBox="20 26 251 60"/, 'viewBox="20 26 60 60"');
// full wordmark: viewBox="20 26 251 60"
const full = svg
  .replace(/width="502" height="120"/, 'width="1004" height="240"');

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_EXE
    || "C:/Users/ASUS/AppData/Local/ms-playwright/chromium_headless_shell-1228/chrome-headless-shell-win64/chrome-headless-shell.exe",
});
const page = await browser.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1 });
const shot = async (markup, w, h, out) => {
  await page.setViewportSize({ width: w, height: h });
  await page.setContent(`<html><body style="margin:0;background:transparent">${markup}</body></html>`);
  await page.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
};
await shot(tile, 384, 384, path.join(ROOT, "scripts", "logo-tile.png"));
await shot(full, 1004, 240, path.join(ROOT, "assets", "logo-wordmark.png"));
await browser.close();
console.log("rendered logo-tile.png and assets/logo-wordmark.png");
