/**
 * Turns a company research report into the fields the company tabs show.
 * Nothing is written by hand here: every string is a slice of research/companies/<slug>.md.
 */
import { companies, products, readRepo } from './data';
import { splitSections } from './validate';
import type { Company } from './types';

export interface Table { head: string[]; rows: string[][] }
export interface Note { label: string; text: string }
export interface System { name: string; detail: string; problem: string; difficulty: string }
export interface Profile {
  lead: string; researched: string;
  money: string[]; payers: string[]; facts: string[]; metrics?: Table; lines?: Table;
  moat: string[]; rivals: string[]; rivalTable?: Table; notes: Note[];
  systems: System[]; hard: string[]; durable: string; unknowns: string;
  sources: { title: string; url: string }[];
}

const cells = (line: string) => line.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());

export function tables(body: string): Table[] {
  const out: Table[] = [];
  const lines = body.split('\n');
  for (let i = 0; i < lines.length - 1; i++) {
    if (!lines[i].startsWith('|') || !/^\|[\s:|-]+\|$/.test(lines[i + 1].trim())) continue;
    const table: Table = { head: cells(lines[i]), rows: [] };
    for (i += 2; i < lines.length && lines[i].startsWith('|'); i++) table.rows.push(cells(lines[i]));
    out.push(table);
  }
  return out;
}

const bullets = (body: string) => body.split('\n').filter((l) => l.startsWith('- ')).map((l) => l.slice(2).trim());
/** "**label**：text" paragraphs or bullets, with any lines that follow them. */
function labelled(body: string): Note[] {
  const out: Note[] = [];
  for (const block of body.split(/\n(?=(?:- )?\*\*)|\n\s*\n/)) {
    const m = /^(?:- )?\*\*(.+?)\*\*\s*[：:]?\s*([\s\S]*)$/.exec(block.trim());
    if (m) out.push({ label: m[1].replace(/[：:]$/, ''), text: m[2].trim() });
  }
  return out;
}

export function profileOf(company: Company): Profile {
  const text = readRepo(company.report);
  const { intro, sections } = splitSections(text);
  const section = (re: RegExp) => sections.find((s) => re.test(s.title))?.body ?? '';
  const business = sections[0]?.body ?? '';
  const product = section(/^2\. /);
  const moatBody = section(/壁垒|护城河/);
  const p: Profile = {
    lead: /^>\s*(.+)$/m.exec(intro)?.[1] ?? '',
    researched: /调研日期\s*(\d{4}-\d{2}-\d{2})/.exec(intro)?.[1] ?? '',
    money: [], payers: [], facts: [], moat: [], rivals: [], notes: [], systems: [], hard: [],
    durable: section(/哪些能力/), unknowns: section(/不清楚|查不到/), sources: [],
  };

  // Business: bullets (most reports), a unit table (large platforms) or bold paragraphs.
  const [first] = tables(business);
  if (first?.head[0] === '业务单元') p.lines = first;
  else if (first?.head[0] === '指标') p.metrics = first;
  for (const n of labelled(business)) {
    if (/怎么赚钱|收入模式|收费方式|收入结构/.test(n.label)) p.money.push(n.text);
    else if (/谁用|谁付费|谁使用|客户/.test(n.label)) p.payers.push(n.text);
    else if (/竞争优势/.test(n.label)) p.moat.push(n.text);
    else if (/^(主要)?竞争(者|对手)?$/.test(n.label)) p.rivals.push(n.text);
    else p.notes.push(n);
  }
  p.rivalTable = tables(business).find((t) => t.head[0] === '对手');
  // Reports with a metrics table use their bullets for forecasts and risks, not facts.
  p.facts = p.metrics ? [] : bullets(business).filter((b) => !b.startsWith('**'));

  // Who uses and who pays, for the reports that have their own engineering-demand part.
  const audience = tables(section(/谁使用/))[0];
  if (audience) p.lines = audience;

  // Products and engineering.
  const [systems] = tables(product);
  if (systems) {
    const layered = /层/.test(systems.head[0]) && systems.head.length > 2 && /产品/.test(systems.head[1]);
    p.systems = systems.rows.map((r) => layered
      ? { name: r[0], detail: r[1] ?? '', problem: '', difficulty: r[2] ?? '' }
      : { name: r[0], detail: '', problem: r[1] ?? '', difficulty: r[2] ?? '' });
    if (/竞争/.test(systems.head[3] ?? '')) {
      p.rivalTable = { head: [systems.head[0], systems.head[1], systems.head[3]], rows: systems.rows.map((r) => [r[0], r[1], r[3]]) };
    }
  }
  p.hard = section(/核心架构/).split('\n').filter((l) => /^\d+\. /.test(l)).map((l) => l.replace(/^\d+\.\s*/, ''));

  // Moat and competition.
  const table = tables(moatBody)[0];
  const pairs: Note[] = table
    ? table.rows.map((r) => ({ label: r[0], text: r[1] }))
    : labelled(moatBody);
  for (const n of pairs) {
    if (/壁垒/.test(n.label)) p.moat.push(n.text);
    else if (/竞争|替代/.test(n.label)) p.rivals.push(n.label === '竞争' ? n.text : `**${n.label}**：${n.text}`);
    else p.notes.push(n);
  }

  const seen = new Set<string>();
  for (const s of sections.filter((s) => !/招聘|面试|岗位/.test(s.title))) {
    for (const m of s.body.matchAll(/\[\[?([^\]]+?)\]?\]\((https?:\/\/[^)\s]+)\)/g)) {
      if (seen.has(m[2])) continue;
      seen.add(m[2]);
      p.sources.push({ title: m[1], url: m[2] });
    }
  }
  return p;
}

const ALIASES: Record<string, string> = { AWS: 'amazon', Azure: 'microsoft', 'Google Cloud': 'google', BigQuery: 'google', ByteDance: 'tiktok-bytedance', Fabric: 'microsoft', Redshift: 'amazon' };
const PRODUCT_NAMES: Record<string, string> = {
  AgentCore: 'aws-bedrock-agentcore', 'Aurora DSQL': 'amazon-aurora-dsql', Lakebase: 'databricks-lakebase', MLflow: 'databricks-mlflow',
  'Cortex Agents': 'snowflake-cortex', Cortex: 'snowflake-cortex', 'Microsoft Foundry': 'microsoft-foundry', Moveworks: 'servicenow-moveworks', 'Notion AI': 'notion-ai',
};

function targets(self: string) {
  const own = companies().find((c) => c.slug === self)?.id;
  const out = new Map<string, string>();
  for (const [name, slug] of Object.entries(PRODUCT_NAMES)) {
    const found = products().find((p) => p.slug === slug);
    if (found && found.company_id !== own) out.set(name, `/products/${slug}`);
  }
  for (const c of companies()) if (c.slug !== self) out.set(c.name, `/companies/${c.slug}`);
  for (const [name, slug] of Object.entries(ALIASES)) if (slug !== self) out.set(name, `/companies/${slug}`);
  return out;
}

const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Links the first mention of each known company or product, outside existing links. */
export function linkEntities(html: string, self: string): string {
  const map = targets(self);
  const re = new RegExp(`(?<![A-Za-z])(${[...map.keys()].sort((a, b) => b.length - a.length).map(escape).join('|')})(?![A-Za-z])`, 'g');
  const used = new Set<string>();
  let inLink = false;
  return html.split(/(<[^>]+>)/).map((part) => {
    if (part.startsWith('<')) {
      if (/^<a[\s>]/.test(part)) inLink = true;
      if (part === '</a>') inLink = false;
      return part;
    }
    return inLink ? part : part.replace(re, (name) => {
      const href = map.get(name)!;
      if (used.has(href)) return name;
      used.add(href);
      return `<a href="${href}">${name}</a>`;
    });
  }).join('');
}

/** Companies the competition text of a report names. */
export function rivalsNamed(company: Company, p: Profile): Company[] {
  const text = [...p.rivals, ...(p.rivalTable?.rows.flat() ?? [])].join(' ');
  const map = targets(company.slug);
  const slugs = new Set<string>();
  for (const [name, href] of map) {
    if (href.startsWith('/companies/') && new RegExp(`(?<![A-Za-z])${escape(name)}(?![A-Za-z])`).test(text)) slugs.add(href.slice('/companies/'.length));
  }
  return companies().filter((c) => slugs.has(c.slug));
}
