import { describe, expect, it } from 'vitest';
import { parse } from 'csv-parse/sync';
import { db, briefProducts, companies, products, publish, readRepo } from '../src/lib/data';
import { createMarkdown, humanize, researchPages, resolveHref } from '../src/lib/markdown';
import { relationToProduct } from '../src/lib/relations';
import { library } from '../src/lib/library';
import { linkEntities, profileOf } from '../src/lib/profile';
import { assertChapters, validateIndex } from '../src/lib/validate';

const product = (slug: string) => products().find((p) => p.slug === slug)!;
const relations = (slug: string) =>
  (product(slug).related_jobs ?? []).flatMap((id) => db().jobById.get(id) ?? []).map((j) => [j.job_id, relationToProduct(j, product(slug)).label]);

describe('data layer', () => {
  it('has one job per intern and new-grad row except historical listings', () => {
    const ids = ['data/jobs-intern.csv', 'data/jobs-new-grad.csv']
      .flatMap((f) => parse(readRepo(f), { columns: true, bom: true }) as { job_id: string }[])
      .filter((r) => !r.job_id.startsWith('JOB-NG-H'));
    expect(db().jobs).toHaveLength(ids.length);
  });

  it('loads the deep and brief products', () => {
    expect(products().length).toBe(Object.keys(db().index.products).length);
    expect(products().length).toBeGreaterThan(0);
    expect(briefProducts().length).toBeGreaterThan(0);
    expect(companies().length).toBeGreaterThan(0);
  });

  it('fails on a missing chapter number and names the file', () => {
    expect(() => assertChapters('## 1. a\n## 2. b', 'products/x/README.md')).toThrow(/products\/x\/README\.md.*3, 4/);
  });

  it('fails on a duplicate company slug', () => {
    const { index, jobs, reference } = db();
    const broken = structuredClone(index);
    broken.companies['CO-001'].slug = broken.companies['CO-002'].slug;
    expect(() => validateIndex(broken, jobs, new Set(reference.keys()))).toThrow(/companies\.yaml.*amazon/);
  });

  it('fails on a missing job reference and names the file', () => {
    const { index, jobs, reference } = db();
    const broken = structuredClone(index);
    broken.products['PRD-175'].related_jobs = ['JOB-NOPE-001'];
    expect(() => validateIndex(broken, jobs, new Set(reference.keys()))).toThrow(/amazon-aurora-dsql\/README\.md.*JOB-NOPE-001/);
  });
});

describe('job and product relations', () => {
  it('never claims a team builds AgentCore', () => {
    expect(relations('aws-bedrock-agentcore').every(([, label]) => label === '练到的能力相关')).toBe(true);
  });
  it('marks the AWS Database jobs for DSQL', () => {
    expect(relations('amazon-aurora-dsql')).toEqual(expect.arrayContaining([['JOB-AMZN-002', '这个团队做这类产品'], ['JOB-NG-018', '这个团队做这类产品']]));
  });
});

describe('text for readers', () => {
  it('replaces internal ids with names', () => {
    expect(humanize('见 JOB-AMZN-002、CAP-05 和 PRD-175')).not.toMatch(/JOB-|CAP-|PRD-/);
    expect(humanize('Unknown')).toBe('未公开');
    expect(humanize('Firecracker（NSDI 2020）')).toBe('Firecracker（NSDI 2020）');
  });
  it('links job ids in markdown and rewrites repository links', () => {
    const md = createMarkdown('products/aws-bedrock-agentcore/README.md');
    expect(md.render('`JOB-AMZN-002`')).toContain('href="/jobs/JOB-AMZN-002"');
    expect(resolveHref('lab.md', 'products/aws-bedrock-agentcore/README.md')).toBe('/products/aws-bedrock-agentcore/lab');
    expect(resolveHref('../../research/companies/amazon.md', 'products/aws-bedrock-agentcore/README.md')).toBe('/companies/amazon');
    expect(resolveHref('../../data/README.md', 'docs/02-target-roles.md')).toContain('github.com');
  });
  it('renders mermaid without loading a web font', () => {
    const html = createMarkdown('README.md').render('```mermaid\nflowchart LR\n  A --> B\n```');
    expect(html).toContain('<svg');
    expect(html).not.toContain('fonts.googleapis');
  });
});

describe('company profiles come from the reports', () => {
  it('finds how every company makes money, its moat and its competitors', () => {
    for (const c of companies()) {
      const p = profileOf(c);
      expect(p.money.length + p.payers.length + (p.lines?.rows.length ?? 0), c.slug).toBeGreaterThan(0);
      expect(p.moat.length, c.slug).toBeGreaterThan(0);
      expect(p.rivals.length + (p.rivalTable?.rows.length ?? 0), c.slug).toBeGreaterThan(0);
    }
  });
  it('links named competitors once and leaves existing links alone', () => {
    const html = linkEntities('<a href="x">Snowflake</a>、Snowflake、Snowflake、Databricks', 'databricks');
    expect(html.match(/companies\/snowflake/g)).toHaveLength(1);
    expect(html).not.toContain('companies/databricks');
  });
});

describe('learning library', () => {
  it('has unique ids and addresses, and places every general resource', () => {
    const { entries } = library();
    expect(new Set(entries.map((e) => e.id)).size).toBe(entries.length);
    expect(new Set(entries.map((e) => e.url)).size).toBe(entries.length);
    const text = readRepo('knowledge/library.yaml');
    for (const id of Object.keys(db().index.resources).filter((id) => id.startsWith('RES-GEN-'))) expect(text, id).toContain(`ref: ${id}`);
  });
});

describe('public build', () => {
  it('leaves out the documents listed in publish.yaml', () => {
    for (const file of publish().research_hidden) {
      expect(researchPages.map((p) => p.file)).not.toContain(file);
      expect(resolveHref(file, 'README.md')).toContain('github.com');
    }
  });
});
