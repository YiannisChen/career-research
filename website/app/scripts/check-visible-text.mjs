// Fails when a built page shows an internal ID or a raw enum value to the reader.
import fs from 'node:fs';
import path from 'node:path';
import { parse } from 'node-html-parser';

const FORBIDDEN = /\b(?:PRD|CO|CAP|SKL|PROB|JOB|SEG|RES|LAB|EXP|CMP|PRJ)-[A-Z]*-?\d[\w-]*|\b(?:title-only|link-only)\b|(?<![A-Za-z][ -])\bpool\b(?![ -][A-Za-z])/g; // "warm pool" is prose, a bare "pool" is the enum
const dist = path.resolve('dist');
if (!fs.existsSync(dist)) { console.error('先运行 npm run build'); process.exit(1); }

let pages = 0;
const errors = [];
for (const file of fs.readdirSync(dist, { recursive: true }).filter((f) => f.endsWith('.html'))) {
  const root = parse(fs.readFileSync(path.join(dist, file), 'utf8'), { blockTextElements: { script: true, style: true, pre: true } });
  // Excluded: "来源与说明", code blocks (commands must stay runnable) and non-text elements.
  root.querySelectorAll('script, style, svg style, pre, .source-notes').forEach((el) => el.remove());
  const found = root.querySelector('body')?.structuredText.match(FORBIDDEN);
  if (found) errors.push(`${file}: ${[...new Set(found)].join(', ')}`);
  pages++;
}
console.log(errors.length ? errors.slice(0, 40).join('\n') + `\n${errors.length} 个页面有问题` : `ok: ${pages} 个页面没有内部 ID 或原始枚举值`);
process.exit(errors.length ? 1 : 0);
