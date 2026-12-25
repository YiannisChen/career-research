/** knowledge/library.yaml, with `ref` entries filled from the resource data and icons attached. */
import fs from 'node:fs';
import path from 'node:path';
import { parse as parseYaml } from 'yaml';
import { db, readRepo } from './data';
import { humanize } from './markdown';

export interface Entry { id: string; name: string; url: string; type: string; level: 'core' | 'deep' | 'reference'; use: string; cat: string; group: string; also: string[]; icon?: string }
export interface Category { id: string; name: string; note: string; focus?: string; aux?: boolean; slots?: string[]; groups: { key: string; name: string }[] }
/** knowledge/learning-plan.yaml: what to study now. Separate from the resources themselves. */
export interface Plan { current: string[]; focus: Record<string, string> }

export const LEVELS = { core: 'Core', deep: 'Deep Dive', reference: 'Reference' } as const;
export const TYPES: Record<string, string> = {
  practice: '练习', course: '课程', book: '书', docs: '文档', video: '视频', blog: '文章', paper: '论文', repo: '开源项目',
  news: '新闻', community: '社区', demo: '演示', template: '模板', research: '产品研究',
};

const iconKey = (url: string) => {
  if (!url.startsWith('http')) return '';
  const u = new URL(url);
  return u.hostname === 'github.com' ? `gh-${u.pathname.split('/')[1].toLowerCase()}` : u.hostname.replace(/^www\./, '');
};
export function iconFor(url: string): string | undefined {
  const file = path.resolve('public/assets/icons/sources.json');
  const sources = JSON.parse(fs.readFileSync(file, 'utf8')) as Record<string, { file: string }>;
  const found = sources[iconKey(url)];
  return found && `/assets/icons/${found.file}`;
}

export function library(): { plan: Plan; categories: Category[]; entries: Entry[]; jobs: { id: string; name: string; url: string; icon?: string }[] } {
  const raw = parseYaml(readRepo('knowledge/library.yaml'));
  const { resources } = db().index;
  const entries: Entry[] = raw.entries.map((e: any) => {
    const ref = e.ref ? resources[e.ref] : undefined;
    if (e.ref && !ref) throw new Error(`knowledge/library.yaml: ${e.id} 引用了不存在的资料 ${e.ref}`);
    const [cat, group] = e.at.split('/');
    const url = e.url ?? ref!.url;
    return { id: e.id, name: humanize(e.name ?? ref!.title), url, type: e.type, level: e.level, use: humanize(e.use ?? ref?.teaches ?? ''), cat, group, also: e.also ?? [], icon: iconFor(url) };
  });
  const places = new Set(raw.categories.flatMap((c: Category) => c.groups.map((g) => `${c.id}/${g.key}`)));
  for (const e of entries) for (const at of [`${e.cat}/${e.group}`, ...e.also]) if (!places.has(at)) throw new Error(`knowledge/library.yaml: ${e.id} 的位置 ${at} 不存在`);
  const ids = new Set<string>();
  for (const e of entries) {
    const fail = (why: string) => { throw new Error(`knowledge/library.yaml: ${e.id} ${why}`); };
    if (ids.has(e.id)) fail('id 重复');
    ids.add(e.id);
    if (!(e.level in LEVELS)) fail(`level 应为 ${Object.keys(LEVELS).join(' / ')}`);
    if (!(e.type in TYPES)) fail(`type 应为 ${Object.keys(TYPES).join(' / ')}`);
    if (!e.name || !e.url) fail('缺少 name 或 url');
  }
  const written = parseYaml(readRepo('knowledge/learning-plan.yaml')) ?? {};
  const plan: Plan = { current: written.current ?? [], focus: written.focus ?? {} };
  const known = new Set([...ids, ...labs().map((l) => `lab-${l.product.slug}`)]);
  for (const id of plan.current) if (!known.has(id)) throw new Error(`knowledge/learning-plan.yaml: current 里的 ${id} 不在 library.yaml 中`);
  for (const id of Object.keys(plan.focus)) if (!raw.categories.some((c: Category) => c.id === id)) throw new Error(`knowledge/learning-plan.yaml: focus 里没有分类 ${id}`);
  const categories = raw.categories.map((c: Category) => ({ ...c, focus: plan.focus[c.id] }));
  return { plan, categories, entries, jobs: raw.jobs.map((j: any) => ({ ...j, icon: iconFor(j.url) })) };
}

export function labs() {
  const { index } = db();
  return Object.values(index.labs).filter((l) => l.page.endsWith('/lab.md')).map((lab) => {
    const product = index.products[lab.product_id];
    return { lab, product, capabilities: Object.values(index.capabilities).filter((c) => c.products.includes(product.id)) };
  });
}
