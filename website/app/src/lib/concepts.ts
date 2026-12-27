/** Concept pages and learning paths: knowledge/concepts/, paths.yaml, product-problems.yaml. */
import { db, frontMatter, readRepo } from './data';
import { createMarkdown, termAttrs } from './markdown';
import { splitSections } from './validate';
import type { Concept, LearningPath } from './types';

export const concepts = (): Concept[] => Object.values(db().index.concepts);
export const paths = (): LearningPath[] => Object.values(db().index.paths);
export const concept = (slug: string): Concept => db().index.concepts[slug];
export const conceptHref = (slug: string) => `/learning/concepts/${slug}`;
export const termLink = (slug: string) => ({ href: conceptHref(slug), ...termAttrs(concept(slug)) });
export const problemsFor = (product: string) => db().index.product_problems.find((p) => p.product === product);

export const DEPTH = { L1: '知道是什么、用在哪', L2: '能解释原理和取舍', L3: '能在代码里用对并定位问题', L4: '能独立实现、测试和调试' } as const;
export const IMPORTANCE = { core: '核心', useful: '有用', background: '背景' } as const;

/** Where a concept sits in the first path that teaches it. */
export function position(slug: string) {
  for (const path of paths()) {
    const order = path.modules.flatMap((m) => m.concepts);
    const i = order.indexOf(slug);
    if (i >= 0) return { path, module: path.modules.find((m) => m.concepts.includes(slug))!, prev: order[i - 1], next: order[i + 1] };
  }
}

/** Questions are a numbered list; each answer is the indented line starting with 答： */
export function checks(body: string, file: string): { q: string; a: string }[] {
  const out: { q: string; a: string }[] = [];
  for (const line of body.split('\n')) {
    const q = /^\d+\.\s+(.+)$/.exec(line);
    const a = /^\s+答[:：]\s*(.+)$/.exec(line);
    if (q) out.push({ q: q[1], a: '' });
    else if (a && out.length) out[out.length - 1].a = a[1];
  }
  if (!out.length || out.some((x) => !x.a)) throw new Error(`${file}: 理解检查的每道题下一行要以“答：”开头`);
  return out;
}

export interface Part { id: string; title: string; html: string; fold?: string }

export function conceptPage(slug: string) {
  const c = concept(slug);
  const md = createMarkdown(c.page);
  const { intro, sections } = splitSections(frontMatter(readRepo(c.page)).body);
  const parts: Part[] = [];
  let questions: { q: string; a: string }[] = [];
  sections.forEach((s, i) => {
    const id = `s${i + 1}`;
    if (s.title === '理解检查') { questions = checks(s.body, c.page); return; }
    const fold = s.title === '练习' ? '练习（回电脑做）' : s.title.startsWith('深入') ? s.title : undefined;
    parts.push({ id, title: s.title, html: md.render(s.body), fold });
  });
  const listed = db().jobById;
  const roles = [...new Set(c.capabilities.flatMap((id) => (db().index.capabilities[id] as unknown as { roles: string[] }).roles))].sort();
  return {
    c, md, intro: md.render(intro.trim()), parts,
    questions: questions.map((x) => ({ q: md.inline(x.q), a: md.inline(x.a), text: x.q })),
    at: position(slug),
    // Benchmark postings with experience requirements are not listed as jobs.
    roles: roles.map((t) => db().index.roles[t]).filter((r) => listed.has(r.job_id)),
  };
}

/** The learning prompt, without the reader's own marks: the browser adds those when copying. */
export function learningPrompt(c: Concept, questions: string[]) {
  const plain = (s: string) => s.replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/`/g, '');
  return [
    `我在学一个知识点：${c.title}（${c.zh}）。`,
    `一句话：${c.short}`,
    `学习目标：${c.depth}，${DEPTH[c.depth]}。具体要求：${c.depth_why}。`,
    c.prerequisites.length ? `前置知识：\n${c.prerequisites.map((s) => `- ${concept(s).zh}：${concept(s).short}`).join('\n')}` : '前置知识：无。',
    '{{marks}}',
    questions.length ? `学完应能回答（先别告诉我答案）：\n${questions.map((q, i) => `${i + 1}. ${plain(q)}`).join('\n')}` : '',
    '请这样教我：先问我 2 个问题判断起点；从一个具体场景讲起，说明最简单的办法为什么不够，再引出这个机制；一次只讲一步，用小例子和图；讲完让我用自己的话回答上面的问题，再指出漏洞。',
    '请区分通用原理、具体产品公开说明过的实现和你的推断或类比；不确定的地方直接说不确定。',
  ].filter(Boolean).join('\n\n');
}
