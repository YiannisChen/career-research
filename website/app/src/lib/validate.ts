import type { Index, Job } from './types';

export const CHAPTERS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

/** Splits markdown on level-2 headings, ignoring headings inside fenced code. */
export function splitSections(body: string): { intro: string; sections: { title: string; body: string }[] } {
  const intro: string[] = [];
  const sections: { title: string; lines: string[] }[] = [];
  let fence = false;
  for (const line of body.split('\n')) {
    if (line.startsWith('```')) fence = !fence;
    if (!fence && line.startsWith('## ')) sections.push({ title: line.slice(3).trim(), lines: [] });
    else (sections.length ? sections[sections.length - 1].lines : intro).push(line);
  }
  return { intro: intro.join('\n'), sections: sections.map((s) => ({ title: s.title, body: s.lines.join('\n').trim() })) };
}

export function assertChapters(markdown: string, file: string): void {
  const found = new Set(splitSections(markdown).sections.map((s) => Number(/^(\d+)\./.exec(s.title)?.[1])));
  const missing = CHAPTERS.filter((n) => !found.has(n));
  if (missing.length) throw new Error(`${file}: 缺少章节编号 ${missing.join(', ')}（约定见 products/README.md）`);
}

function unique(values: string[], what: string, file: string): void {
  const seen = new Set<string>();
  for (const v of values) {
    if (seen.has(v)) throw new Error(`${file}: 重复的 ${what} "${v}"`);
    seen.add(v);
  }
}

export function validateIndex(index: Index, jobs: Job[], referenceIds = new Set<string>()): void {
  const file = 'knowledge/index.json';
  unique(Object.values(index.companies).map((c) => c.slug), '公司 slug', 'knowledge/companies.yaml');
  const segments = Object.values(index.segments);
  unique(segments.map((s) => `${s.company_id}/${s.slug}`), '业务单元 slug', 'knowledge/segments.yaml');
  const productSlugs = Object.values(index.products).map((p) => p.slug);
  const briefSlugs = segments.flatMap((s) => s.categories.flatMap((c) => c.products.filter((p) => !p.id).map((p) => p.slug)));
  unique([...productSlugs, ...briefSlugs], '产品 slug', 'products/ 与 knowledge/segments.yaml');
  unique(jobs.map((j) => j.job_id), 'job_id', 'data/jobs-intern.csv 与 jobs-new-grad.csv');

  const need = (ok: unknown, msg: string) => { if (!ok) throw new Error(msg); };
  const jobIds = new Set(jobs.map((j) => j.job_id));
  for (const p of Object.values(index.products)) {
    need(index.companies[p.company_id], `${p.page}: 找不到公司 ${p.company_id}`);
    for (const j of p.related_jobs ?? []) need(jobIds.has(j) || referenceIds.has(j), `${p.page}: related_jobs 引用了不存在的岗位 ${j}`);
  }
  for (const s of segments) for (const c of s.categories) {
    for (const p of c.products) if (p.id) need(index.products[p.id]?.slug === p.slug, `knowledge/segments.yaml: 产品 ${p.id} 不存在或 slug 不是 ${p.slug}`);
    for (const id of c.capabilities) need(index.capabilities[id], `knowledge/segments.yaml: 找不到能力 ${id}`);
    for (const id of c.problems) need(index.problems[id], `knowledge/segments.yaml: 找不到问题 ${id}`);
  }
  for (const t of index.teams) for (const j of t.jobs) {
    need(jobIds.has(j) || j.startsWith('JOB-NG-H'), `knowledge/teams.yaml: 团队 ${t.name} 引用了不存在的岗位 ${j}`);
  }
  need(Object.keys(index.companies).length > 0, `${file}: 没有公司`);
}
