import { db, frontMatter, placement, readRepo, roadmapTier } from './data';
import { createMarkdown } from './markdown';
import { picks } from './labels';
import { relationToProduct } from './relations';
import { splitSections } from './validate';
import type { Product } from './types';

/** Everything the product modules read, built from the README and the knowledge layer. */
export function productContext(p: Product) {
  const { index, jobById } = db();
  const md = createMarkdown(p.page);
  const { intro, sections } = splitSections(frontMatter(readRepo(p.page)).body);
  const chapter = (n: number) => sections.find((s) => s.title.startsWith(`${n}.`))!;
  const named = (title: string) => sections.find((s) => s.title.startsWith(title));
  const resources = Object.values(index.resources).filter((r) => r.product_id === p.id).sort((a, b) => (a.order ?? 0) - (b.order ?? 0));
  const lab = Object.values(index.labs).find((l) => l.product_id === p.id && l.page.endsWith('/lab.md'));
  const links = p.entry_links ?? [
    ...(p.official_url ? [{ kind: 'official', label: '产品页', url: p.official_url }] : []),
    ...(p.demo_url ? [{ kind: 'demo', label: '演示', url: p.demo_url }] : []),
  ];
  return {
    index, md, chapter, named, resources, lab, links,
    lead: /^>.*(?:\n>.*)*/m.exec(intro)?.[0] ?? '',
    html: (n: number) => md.render(chapter(n).body),
    title: (n: number) => chapter(n).title.replace(/^\d+\.\s*/, '').replace(/（.*）/, ''),
    videos: resources.filter((r) => r.type === 'video'),
    primary: picks(resources).filter((r) => r.type !== 'video'),
    caps: Object.values(index.capabilities).filter((c) => c.products.includes(p.id)),
    related: (p.related_jobs ?? []).flatMap((id) => jobById.get(id) ?? []).map((job) => ({ job, relation: relationToProduct(job, p) })),
    comparisons: Object.values(index.comparisons).filter((c) => c.source_page === p.page),
    at: placement(p.id),
    tier: roadmapTier(p.id),
  };
}

export const moduleTabs = (slug: string, hasLab: boolean) => [
  { id: '', label: 'Overview' },
  { id: 'architecture', label: 'Architecture & Engineering' },
  { id: 'competitors', label: 'Competitors' },
  { id: 'resources', label: 'Learning Resources' },
  ...(hasLab ? [{ id: 'lab', label: 'Hands-on Lab' }] : []),
  { id: 'careers', label: 'Related Careers' },
].map((t) => ({ ...t, href: t.id ? `/products/${slug}/${t.id}` : `/products/${slug}` }));
