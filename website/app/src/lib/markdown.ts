import path from 'node:path';
import MarkdownIt from 'markdown-it';
import { renderMermaidSVG } from 'beautiful-mermaid';
import { db, GITHUB, companies, products, publish } from './data';

const RESEARCH: Record<string, string> = {
  'docs/00-mentor-summary.md': 'mentor-brief',
  'CAREER-THESIS.md': 'career-thesis',
  'docs/01-career-positioning.md': 'career-positioning',
  'docs/02-target-roles.md': 'target-roles',
  'docs/03-skills-capabilities.md': 'skills',
  'docs/04-project-roadmap.md': 'projects',
  'docs/05-recruiting-strategy.md': 'recruiting',
  'research/market-trends/2029-new-grad-outlook.md': '2029-outlook',
  'research/market-trends/2027-us-masters-countercyclical-entry.md': '2027-entry',
  'research/market-trends/2024-2027-historical-recruiting.md': 'recruiting-history',
};
const hidden = new Set(publish().research_hidden);
export const researchPages = Object.entries(RESEARCH).filter(([file]) => !hidden.has(file)).map(([file, slug]) => ({ file, slug }));

/** Maps a repository path to a site URL, or to GitHub when the site has no page for it. */
export function siteUrl(repoPath: string): string {
  if (RESEARCH[repoPath] && !hidden.has(repoPath)) return `/research/${RESEARCH[repoPath]}`;
  const product = products().find((p) => p.page === repoPath);
  if (product) return `/products/${product.slug}`;
  const lab = /^products\/([^/]+)\/lab\.md$/.exec(repoPath);
  if (lab) return `/products/${lab[1]}/lab`;
  if (/^products\/[^/]+\/images\//.test(repoPath)) return `/media/${repoPath.slice('products/'.length)}`;
  const concept = /^knowledge\/concepts\/([a-z0-9-]+)\.md$/.exec(repoPath);
  if (concept && db().index.concepts[concept[1]]) return `/learning/concepts/${concept[1]}`;
  const company = companies().find((c) => c.report === repoPath);
  if (company) return `/companies/${company.slug}`;
  return GITHUB + repoPath;
}

export function resolveHref(href: string, from: string): string {
  if (/^([a-z]+:|#)/i.test(href)) return href;
  const [p, hash] = href.split('#');
  const target = siteUrl(path.posix.normalize(path.posix.join(path.posix.dirname(from), p)).replace(/\/$/, ''));
  return hash && !target.startsWith('/research') ? `${target}#${hash}` : target;
}

type Md = InstanceType<typeof MarkdownIt>;
type Token = ReturnType<Md['parse']>[number];

const ID = /\b(JOB-[A-Z]+-H?\d+|PRD-\d+|CO-\d{3}|CAP-\d+|SKL-\d+|PROB-\d+|PRJ-\d+|(?:RES|EXP|LAB)-[A-Z0-9]+-[A-Z0-9-]*\d|T[1-6])\b/g;

export function idName(id: string): { text: string; href?: string } {
  const { index, jobById, reference } = db();
  const cited = reference.get(id);
  if (cited?.job_id.startsWith('JOB-NG-H')) return { text: '历史列表记录' };
  if (cited) return { text: `${cited.company} · ${cited.title}（有经验岗位，只作参照）`, href: cited.url };
  if (id.startsWith('JOB-')) {
    const j = jobById.get(id);
    return j ? { text: `${j.company} · ${j.title}`, href: `/jobs/${id}` } : { text: '历史列表记录' };
  }
  if (/^T[1-6]$/.test(id)) return { text: index.roles[id]?.label ?? '' };
  if (id.startsWith('PRD-')) {
    const p = index.products[id];
    if (p) return { text: p.name, href: `/products/${p.slug}` };
    return { text: Object.values(index.segments).find((s) => s.dashboard_id === id)?.name ?? '' };
  }
  if (id.startsWith('CO-')) return { text: index.companies[id]?.name ?? '' };
  if (id.startsWith('CAP-')) return { text: index.capabilities[id]?.name ?? '', href: index.capabilities[id] && `/learning/capabilities/${id}` };
  if (id.startsWith('SKL-')) return { text: index.skills[id]?.name ?? '' };
  if (id.startsWith('PRJ-')) return { text: index.projects[id]?.name ?? '' };
  if (id.startsWith('PROB-')) return { text: index.problems[id]?.engineering ?? '' };
  return { text: index.resources[id]?.title ?? index.labs[id]?.title ?? '' };
}

/** Plain-text version of the data-mapping rules, for YAML and CSV strings. */
export function humanize(text: string): string {
  return text
    .replace(ID, (id) => idName(id).text)
    .replace(/(\S{2,})(?: ?[（(]| )\1[)）]?(?=\s|$|[，。、：；|])/g, '$1')
    .replace(/\bUnknown\b/g, '未公开');
}

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** The renderer has no gantt support, so a gantt chart becomes a dated table. */
function ganttTable(source: string): string {
  let section = '';
  const rows = source.split('\n').flatMap((line) => {
    const s = /^\s*section\s+(.+)$/.exec(line);
    if (s) section = s[1];
    const t = /^\s*(.+?)\s*:\s*(\d{4}-\d{2}-\d{2}),\s*(\d{4}-\d{2}-\d{2})\s*$/.exec(line);
    return t ? [`<tr><td>${esc(section)}</td><td>${esc(t[1])}</td><td>${t[2].slice(0, 7)} 至 ${t[3].slice(0, 7)}</td></tr>`] : [];
  });
  return `<div class="table-wrap"><table><thead><tr><th>阶段</th><th>事项</th><th>时间</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}

export function mermaid(source: string): string {
  if (/^\s*gantt\b/.test(source)) return ganttTable(source);
  // The library links a web font; drop it so pages make no third-party requests.
  const svg = renderMermaidSVG(source, { bg: 'var(--page)', fg: 'var(--ink)', transparent: true })
    .replace(/@import url\([^)]*\);/g, '');
  return `<figure class="diagram zoomable" tabindex="0" role="button" aria-label="放大架构图">${svg}<figcaption>点击放大</figcaption></figure>`;
}

export function media(src: string, alt: string): string {
  if (/\.gif($|\?)/i.test(src))
    return `<span class="media-slot" data-media="gif" data-src="${esc(src)}" data-alt="${esc(alt)}"><button type="button">▶ 播放录屏</button><span class="media-caption">${esc(alt)}</span></span>`;
  return `<a class="shot zoomable" href="${esc(src)}" target="_blank" rel="noopener noreferrer"><img src="${esc(src)}" alt="${esc(alt)}" loading="lazy" width="1600" height="900"></a>`;
}

/** A link carrying these opens a short explanation first; without scripts it is an ordinary link. */
export const termAttrs = (c: { title: string; zh: string; short: string }) =>
  ({ 'data-term': c.zh === c.title ? c.title : `${c.title} · ${c.zh}`, 'data-short': c.short });

const slugify = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '');

function renderer(from: string, slugs: Map<string, number>): Md {
  const md = new MarkdownIt({ html: false, linkify: true });
  md.linkify.set({ fuzzyLink: false, fuzzyEmail: false });
  md.core.ruler.push('site', (state) => {
    for (let i = 0; i < state.tokens.length; i++) {
      const token = state.tokens[i];
      if (token.type === 'heading_open') {
        const base = slugify(humanize(state.tokens[i + 1].content.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1'))) || 'section';
        const n = (slugs.get(base) ?? 0) + 1;
        slugs.set(base, n);
        token.attrSet('id', n > 1 ? `${base}-${n}` : base);
      }
      if (token.type !== 'inline' || !token.children) continue;
      const out: Token[] = [];
      let inLink = 0;
      for (const child of token.children) {
        if (child.type === 'link_open') {
          inLink++;
          const href = resolveHref(decodeURI(String(child.attrGet('href') ?? '')), from);
          child.attrSet('href', href);
          const term = db().index.concepts[/^\/learning\/concepts\/([a-z0-9-]+)/.exec(href)?.[1] ?? ''];
          if (term) for (const [k, v] of Object.entries(termAttrs(term))) child.attrSet(k, v);
          if (/^https?:/.test(href)) { child.attrSet('target', '_blank'); child.attrSet('rel', 'noopener noreferrer'); child.attrSet('class', 'ext'); }
        }
        if (child.type === 'link_close') inLink--;
        if (child.type === 'image') child.attrSet('src', resolveHref(String(child.attrGet('src') ?? ''), from));
        if (child.type === 'code_inline' && new RegExp(`^(${ID.source})$`).test(child.content)) child.type = 'text';
        if (child.type !== 'text') { out.push(child); continue; }
        let last = 0;
        const push = (type: string, content: string) => { const t = new state.Token(type, '', 0); t.content = content; out.push(t); };
        for (const m of child.content.matchAll(ID)) {
          const { text, href } = idName(m[0]);
          push('text', child.content.slice(last, m.index));
          if (href && !inLink) {
            const open = new state.Token('link_open', 'a', 1);
            open.attrSet('href', href);
            if (href.startsWith('http')) { open.attrSet('target', '_blank'); open.attrSet('rel', 'noopener noreferrer'); open.attrSet('class', 'ext'); }
            out.push(open);
            push('text', text);
            out.push(new state.Token('link_close', 'a', -1));
          } else if (!child.content.slice(0, m.index).trimEnd().endsWith(text)) push('text', text);
          last = m.index! + m[0].length;
        }
        push('text', child.content.slice(last).replace(/\bUnknown\b/g, '未公开'));
      }
      token.children = out;
    }
  });
  const fence = md.renderer.rules.fence!;
  md.renderer.rules.fence = (tokens, idx, options, env, self) =>
    tokens[idx].info.trim() === 'mermaid' ? mermaid(tokens[idx].content) : fence(tokens, idx, options, env, self);
  md.renderer.rules.image = (tokens, idx) => media(String(tokens[idx].attrGet('src') ?? ''), tokens[idx].content);
  md.renderer.rules.table_open = () => '<div class="table-wrap" tabindex="0"><table>';
  md.renderer.rules.table_close = () => '</table></div>';
  md.renderer.rules.heading_close = (tokens, idx) => {
    const id = tokens[idx - 2].attrGet('id');
    return `<a class="anchor" href="#${id}" aria-label="本节链接">#</a></${tokens[idx].tag}>`;
  };
  return md;
}

const strip = (text: string) => text.replace(/<!--[\s\S]*?-->/g, '');

/** One instance per page keeps heading ids unique across its sections. */
export function createMarkdown(from: string) {
  const md = renderer(from, new Map());
  const render = (tokens: Token[], env = {}) => md.renderer.render(tokens, md.options, env);
  return {
    render: (text: string): string => render(md.parse(strip(text), {})),
    inline: (text: string): string => md.renderInline(text),
    /** Splits after the first top-level table (or mermaid diagram): [shown, folded]. */
    split(text: string, at: 'table' | 'mermaid'): [string, string] {
      const env = {};
      const tokens = md.parse(strip(text), env);
      const i = tokens.findIndex((t) => t.level === 0 && (at === 'table' ? t.type === 'table_close' : t.type === 'fence' && t.info.trim() === 'mermaid'));
      if (i < 0) return [render(tokens, env), ''];
      return [render(tokens.slice(0, i + 1), env), render(tokens.slice(i + 1), env)];
    },
  };
}
