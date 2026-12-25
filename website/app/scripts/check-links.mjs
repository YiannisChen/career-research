// Fails when a built page links to a page or file of this site that does not exist.
import fs from 'node:fs';
import path from 'node:path';
import { parse } from 'node-html-parser';

const dist = path.resolve('dist');
if (!fs.existsSync(dist)) { console.error('先运行 npm run build'); process.exit(1); }
const exists = (url) => {
  const file = path.join(dist, decodeURIComponent(url.split(/[?#]/)[0]));
  return fs.existsSync(path.join(file, 'index.html')) || (fs.existsSync(file) && fs.statSync(file).isFile());
};

const broken = new Map();
let pages = 0;
for (const file of fs.readdirSync(dist, { recursive: true }).filter((f) => f.endsWith('.html'))) {
  pages++;
  for (const el of parse(fs.readFileSync(path.join(dist, file), 'utf8')).querySelectorAll('a[href], img[src]')) {
    const url = el.getAttribute('href') ?? el.getAttribute('src');
    if (url.startsWith('/') && !url.startsWith('//') && !exists(url)) broken.set(url, file);
  }
}
console.log(broken.size ? [...broken].slice(0, 40).map(([url, file]) => `${file} -> ${url}`).join('\n') + `\n${broken.size} 个站内链接打不开` : `ok: ${pages} 个页面的站内链接都能打开`);
process.exit(broken.size ? 1 : 0);
