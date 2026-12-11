// Render <out-dir>/card.html to <out-dir>/card.png (1200x630) for Open Graph and Twitter.
// Usage: node card.mjs <out-dir>
import { createRequire } from 'module';
import path from 'path';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const dir = path.resolve(process.argv[2]);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
await page.goto('file://' + path.join(dir, 'card.html'));
await page.screenshot({ path: path.join(dir, 'card.png') });
await browser.close();
