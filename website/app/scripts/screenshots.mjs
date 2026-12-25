// Screenshots of the reference pages from a running preview server.
// Usage: node scripts/screenshots.mjs <output-dir> [base-url]
import { chromium } from '@playwright/test';

const [out, base = 'http://localhost:4322'] = process.argv.slice(2);
if (!out) throw new Error('用法：node scripts/screenshots.mjs <输出目录> [地址]');

const PAGES = [
  ['companies', '/companies'],
  ['companies-list', '/companies?view=list'],
  ['amazon', '/companies/amazon'],
  ['amazon-business', '/companies/amazon/business'],
  ['amazon-competitors', '/companies/amazon/competitors'],
  ['amazon-products', '/companies/amazon/products'],
  ['amazon-resources', '/companies/amazon/resources'],
  ['agentcore', '/products/aws-bedrock-agentcore'],
  ['agentcore-architecture', '/products/aws-bedrock-agentcore/architecture'],
  ['agentcore-careers', '/products/aws-bedrock-agentcore/careers'],
  ['dsql', '/products/amazon-aurora-dsql'],
  ['dsql-competitors', '/products/amazon-aurora-dsql/competitors'],
  ['dsql-resources', '/products/amazon-aurora-dsql/resources'],
  ['jobs', '/jobs'],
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
for (const [name, url] of [['m-companies', '/companies'], ['m-agentcore', '/products/aws-bedrock-agentcore'], ['m-jobs', '/jobs']]) {
  await page.goto(base + url, { waitUntil: 'networkidle' });
  await page.screenshot({ path: `${out}/${name}.png` });
}
await page.setViewportSize({ width: 1440, height: 900 });
await page.emulateMedia({ colorScheme: 'dark' });
for (const [name, url] of [['dark-amazon', '/companies/amazon'], ['dark-jobs', '/jobs']]) {
  await page.goto(base + url, { waitUntil: 'networkidle' });
  await page.screenshot({ path: `${out}/${name}.png` });
}
console.log(errors.length ? errors : 'no console errors');
await browser.close();
