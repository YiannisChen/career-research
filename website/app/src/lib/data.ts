import fs from 'node:fs';
import path from 'node:path';
import { parse as parseCsv } from 'csv-parse/sync';
import { parse as parseYaml } from 'yaml';
import type { Company, Index, Job, Product, Segment, Team } from './types';
import { assertChapters, validateIndex } from './validate';

/** Repository root. Commands run from website/app. */
export const ROOT = path.resolve(process.cwd(), '../..');
export const GITHUB = 'https://github.com/YiannisChen/career-research/blob/main/';

export function readRepo(file: string): string {
  const full = path.join(ROOT, file);
  if (!fs.existsSync(full)) throw new Error(`找不到文件 ${file}`);
  return fs.readFileSync(full, 'utf8');
}

export function frontMatter(text: string): { data: Record<string, any>; body: string } {
  const m = /^---\n([\s\S]*?)\n---\n/.exec(text);
  return m ? { data: parseYaml(m[1]), body: text.slice(m[0].length) } : { data: {}, body: text };
}

function load() {
  const index = JSON.parse(readRepo('knowledge/index.json')) as Index;
  let jobs = ['data/jobs-intern.csv', 'data/jobs-new-grad.csv']
    .flatMap((f) => parseCsv(readRepo(f), { columns: true, bom: true, skip_empty_lines: true }) as Job[])
    ;
  const history = jobs.filter((j) => j.job_id.startsWith('JOB-NG-H'));
  jobs = jobs.filter((j) => !j.job_id.startsWith('JOB-NG-H'));
  // Experienced and historical postings are reference material: never listed, but text may cite them.
  const experienced = parseCsv(readRepo('data/jobs-experienced-sample.csv'), { columns: true, bom: true, skip_empty_lines: true }) as Job[];
  const reference = new Map([...experienced, ...history].map((j) => [j.job_id, j]));
  validateIndex(index, jobs, new Set(reference.keys()));
  for (const p of Object.values(index.products)) assertChapters(readRepo(p.page), p.page);
  return { index, jobs, reference, jobById: new Map(jobs.map((j) => [j.job_id, j])) };
}

let cache: ReturnType<typeof load> | undefined;
let stamp = 0;
export function db() {
  // In dev, re-read when the repository data changed recently enough to matter.
  if (import.meta.env?.DEV && Date.now() - stamp > 2000) cache = undefined;
  if (!cache) { cache = load(); stamp = Date.now(); }
  return cache;
}

export const companies = (): Company[] => Object.values(db().index.companies);
export const products = (): Product[] => Object.values(db().index.products);
export const segmentsOf = (companyId: string): Segment[] =>
  Object.values(db().index.segments).filter((s) => s.company_id === companyId).sort((a, b) => a.order - b.order);
export const jobsOf = (companyName: string): Job[] => db().jobs.filter((j) => j.company === companyName);
export const productsOf = (companyId: string): Product[] => products().filter((p) => p.company_id === companyId);
export const teamOf = (jobId: string): Team | undefined => db().index.teams.find((t) => t.jobs.includes(jobId));
export const companyByName = (name: string) => companies().find((c) => c.name === name);
export const roadmapTier = (productId: string) => {
  const t = db().index.roadmap.products.find((p) => p.id === productId)?.tier;
  return t ? { core: '必修', elective: '选修' }[t] : undefined;
};

export interface BriefProduct { slug: string; name: string; one_liner: string; official_url?: string; competitors?: string[]; segment: Segment; category: Segment['categories'][number] }
export const briefProducts = (): BriefProduct[] =>
  Object.values(db().index.segments).flatMap((segment) =>
    segment.categories.flatMap((category) => category.products.filter((p) => !p.id).map((p) => ({ ...p, segment, category }))));

/** Where a deep product sits in the company's business layout. */
export function placement(productId: string) {
  for (const segment of Object.values(db().index.segments))
    for (const category of segment.categories)
      if (category.products.some((p) => p.id === productId)) return { segment, category };
}

export const reportLead = (file: string): string => /^>\s*(.+)$/m.exec(readRepo(file))?.[1] ?? '';

export interface Financials {
  company_id: string; period: string; source: string; checked: string; revenue: number; revenue_growth: number;
  operating_income: number; capex_note?: string; note?: string;
  lines: { name: string; segment: string; revenue: number; growth: number; operating_income?: number }[];
}
export const financialsOf = (companyId: string): Financials | undefined =>
  (parseYaml(readRepo('knowledge/financials.yaml')) as Financials[]).find((f) => f.company_id === companyId);

/** Products with the redesigned multi-page layout. The rest keep one page until it is approved. */
export const MODULAR = ['aws-bedrock-agentcore', 'amazon-aurora-dsql'];
