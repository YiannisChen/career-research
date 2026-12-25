// Screenshots of the reference pages from a running preview server.
// Usage: node scripts/screenshots.mjs <output-dir> [base-url]
import { chromium } from '@playwright/test';

const [out, base = 'http://localhost:4322'] = process.argv.slice(2);
if (!out) throw new Error('用法：node scripts/screenshots.mjs <输出目录> [地址]');

const PAGES = [
  ['companies', '/companies'], ['amazon', '/companies/amazon'], ['databricks', '/companies/databricks'], ['databricks-products', '/companies/databricks/products'],
  ['databricks-competitors', '/companies/databricks/competitors'], ['stripe', '/companies/stripe'], ['google-business', '/companies/google/business'],
  ['agentcore', '/products/aws-bedrock-agentcore'], ['lakebase', '/products/databricks-lakebase'], ['products', '/products'], ['jobs', '/jobs'],
  ['learning', '/learning'], ['learning-projects', '/learning/projects'], ['learning-dsa', '/learning/dsa'], ['learning-cs', '/learning/cs'], ['learning-industry', '/learning/industry'], ['ms', '/companies/microsoft'], ['rubrik', '/companies/rubrik'], ['now-res', '/companies/servicenow/resources'], ['strategy', '/strategy'],
];

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
for (const [name, url] of PAGES) {
  await page.goto(base + url, { waitUntil: 'networkidle' });
  await page.screenshot({ path: `${out}/${name}.png` });
}
await page.setViewportSize({ width: 390, height: 844 });
for (const [name, url] of [['m-companies', '/companies'], ['m-agentcore', '/products/aws-bedrock-agentcore'], ['m-jobs', '/jobs'], ['m-learning', '/learning'], ['m-strategy', '/strategy'], ['m-databricks', '/companies/databricks']]) {
  await page.goto(base + url, { waitUntil: 'networkidle' });
  await page.screenshot({ path: `${out}/${name}.png` });
}
await page.setViewportSize({ width: 1440, height: 900 });
await page.emulateMedia({ colorScheme: 'dark' });
for (const [name, url] of [['dark-amazon', '/companies/amazon'], ['dark-jobs', '/jobs'], ['dark-strategy', '/strategy'], ['dark-learning', '/learning'], ['dark-projects', '/learning/projects']]) {
  await page.goto(base + url, { waitUntil: 'networkidle' });
  await page.screenshot({ path: `${out}/${name}.png` });
}
await page.emulateMedia({ colorScheme: 'light' });
await page.setViewportSize({ width: 1440, height: 900 });
await page.goto(base + '/jobs', { waitUntil: 'networkidle' });
await page.locator('[data-item]:visible a.title').first().click();
await page.locator('dialog.drawer [data-job]').waitFor();
await page.waitForTimeout(1200);
await page.screenshot({ path: `${out}/jobs-preview.png` });
console.log(errors.length ? errors : 'no console errors');
await browser.close();
