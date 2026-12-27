/** Term popovers, reading state, evidence badges and the copyable learning prompt. All state stays in this browser. */
import { status, type Attempt } from './competency-core';
import { reading, type Reading } from './reading-core';

const KEY = 'learning:mastery';
const PROMPT: Record<Reading, string> = { '': '没打开过', reading: '打开过，没确认读完', done: '读过' };
const read = <T>(key: string, fallback: T): T => {
  try { return JSON.parse(localStorage.getItem(key) ?? '') as T; } catch { return fallback; }
};
const marks = () => read<Record<string, string>>(KEY, {});
const page = document.querySelector<HTMLElement>('[data-concept]');

/** A concept counts as verified only through an independent pass of one of its tasks. */
function verified(ids: string | undefined, attempts: Attempt[]) {
  return !!ids && ids.split(' ').some((id) => status(attempts.filter((a) => a.task === id)).stage > 0);
}

function paint() {
  const m = marks();
  const attempts = read<Attempt[]>('learning:attempts', []);
  for (const el of document.querySelectorAll<HTMLElement>('[data-mark-of]')) {
    const state = reading(m[el.dataset.markOf!]);
    el.dataset.read = state;
    const icon = state && Object.assign(document.createElement('i'), { textContent: state === 'done' ? '✓' : '◐', title: state === 'done' ? '已读' : '阅读中' });
    icon && icon.setAttribute('aria-label', icon.title);
    const badge = verified(el.dataset.tasks, attempts) && Object.assign(document.createElement('b'), { textContent: '已验证', title: '独立通过过相关练习' });
    el.replaceChildren(...[icon, badge].filter((x): x is HTMLElement => !!x));
  }
  for (const b of document.querySelectorAll<HTMLButtonElement>('[data-read-toggle]')) {
    const done = reading(m[b.dataset.readToggle!]) === 'done';
    b.setAttribute('aria-pressed', String(done));
    b.textContent = done ? '✓ 已读 · 撤销' : '标记已读';
  }
  const hint = document.querySelector<HTMLElement>('[data-read-hint]');
  if (hint && page && reading(m[page.dataset.concept!]) === 'done') hint.hidden = true;
  const box = document.querySelector<HTMLTextAreaElement>('[data-prompt]');
  if (box) {
    const known = (JSON.parse(box.dataset.prereqs!) as [string, string][]).map(([slug, name]) => `- ${name}：${PROMPT[reading(m[slug])]}`);
    box.value = box.dataset.template!.replace('{{marks}}\n\n', known.length ? `我对前置知识的阅读情况（自报，不代表掌握）：\n${known.join('\n')}\n\n` : '');
  }
}
addEventListener('pageshow', paint);
addEventListener('storage', paint);

const setMark = (slug: string, value: string) => localStorage.setItem(KEY, JSON.stringify({ ...marks(), [slug]: value }));
document.addEventListener('click', (e) => {
  const b = (e.target as Element).closest<HTMLButtonElement>('[data-read-toggle]');
  if (!b) return;
  const slug = b.dataset.readToggle!;
  setMark(slug, reading(marks()[slug]) === 'done' ? 'reading' : 'done');
  paint();
});

if (page) {
  const slug = page.dataset.concept!;
  if (!reading(marks()[slug])) setMark(slug, 'reading');
  // Suggest marking as read once the end has been seen and the page was in front for a while. Never mark by itself.
  let seconds = 0;
  let end = false;
  new IntersectionObserver((entries) => { end ||= entries.some((x) => x.isIntersecting); }).observe(page.querySelector('[data-read-end]')!);
  const timer = setInterval(() => {
    if (document.visibilityState === 'visible') seconds++;
    if (seconds < 45 || !end) return;
    page.querySelector<HTMLElement>('[data-read-hint]')!.hidden = reading(marks()[slug]) === 'done';
    clearInterval(timer);
  }, 1000);
}

document.querySelector('[data-copy-prompt]')?.addEventListener('click', async () => {
  const box = document.querySelector<HTMLTextAreaElement>('[data-prompt]')!;
  try {
    await navigator.clipboard.writeText(box.value);
    document.querySelector<HTMLElement>('[data-copied]')!.hidden = false;
  } catch {
    box.closest('details')!.open = true;
    box.select();
  }
});

// A term link shows two or three lines first; the full page is one more click. Modified clicks behave normally.
let pop: HTMLElement | undefined;
let from: HTMLAnchorElement | undefined;
const close = () => { pop?.remove(); pop = undefined; };
document.addEventListener('click', (e) => {
  const target = e.target as Element;
  if (pop?.contains(target)) {
    if (target.closest('[data-close]')) { close(); from?.focus(); }
    return;
  }
  const a = target.closest<HTMLAnchorElement>('a[data-term]');
  close();
  if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  from = a;
  pop = document.createElement('div');
  pop.className = 'term-pop';
  pop.setAttribute('role', 'dialog');
  pop.setAttribute('aria-label', a.dataset.term!);
  const title = Object.assign(document.createElement('strong'), { textContent: a.dataset.term });
  const short = Object.assign(document.createElement('span'), { textContent: a.dataset.short });
  const actions = Object.assign(document.createElement('div'), { className: 'term-actions' });
  const more = Object.assign(document.createElement('a'), { href: a.getAttribute('href')!, textContent: '完整页面 →' });
  // While reading, the full page opens beside what is being read.
  if (/^\/(learning\/(concepts|paths)|products)\//.test(location.pathname)) { more.target = '_blank'; more.rel = 'noopener'; }
  const shut = Object.assign(document.createElement('button'), { type: 'button', textContent: '关闭' });
  shut.dataset.close = '';
  actions.append(more, shut);
  pop.append(title, short, actions);
  // Inside an open <dialog> (the job drawer) the popover must live in the dialog to be on top.
  (a.closest('dialog') ?? document.body).append(pop);
  const r = a.getBoundingClientRect();
  pop.style.left = `${Math.max(12, Math.min(r.left, innerWidth - pop.offsetWidth - 12))}px`;
  pop.style.top = `${r.bottom + pop.offsetHeight + 8 < innerHeight ? r.bottom + 8 : Math.max(60, r.top - pop.offsetHeight - 8)}px`;
  more.focus();
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && pop) { close(); from?.focus(); } });
addEventListener('scroll', () => { if (pop && innerWidth >= 700) close(); }, { passive: true });
// On a concept page, show the path the reader came from (?path=) in the tree and the next/previous links.
function showPath(id: string | null) {
  const blocks = [...document.querySelectorAll<HTMLElement>('[data-path]')];
  if (!id || !blocks.some((b) => b.dataset.path === id)) return;
  for (const b of blocks) b.hidden = b.dataset.path !== id;
  const at = document.querySelector<HTMLElement>(`.tree [data-path="${CSS.escape(id)}"]`)!.dataset;
  const [, path, module] = document.querySelectorAll<HTMLAnchorElement>('.crumbs a');
  path.textContent = at.title!;
  path.href = `/learning/paths/${id}`;
  module.textContent = at.module!;
  module.href = `/learning/paths/${id}#${at.moduleId}`;
}
if (page) {
  showPath(new URLSearchParams(location.search).get('path'));
  document.querySelector('.tree:not([hidden]) [data-path]:not([hidden]) a[aria-current]')?.scrollIntoView({ block: 'nearest' });
  document.addEventListener('click', (e) => {
    const a = (e.target as Element).closest<HTMLAnchorElement>('a[data-switch]');
    if (!a) return;
    e.preventDefault();
    history.replaceState(history.state, '', a.getAttribute('href'));
    showPath(a.dataset.switch!);
  });
}

type Seen = { slug: string; zh: string };
const seen = (): Seen[] => {
  try { return JSON.parse(localStorage.getItem('learning:concepts') ?? '[]'); } catch { return []; }
};
if (page) {
  const slug = page.dataset.concept!;
  localStorage.setItem('learning:concepts', JSON.stringify([{ slug, zh: page.dataset.title! }, ...seen().filter((x) => x.slug !== slug)].slice(0, 6)));
}
const recentBox = document.querySelector<HTMLElement>('[data-recent-concepts]');
function recentConcepts() {
  if (!recentBox) return;
  const items = seen();
  recentBox.hidden = items.length === 0;
  recentBox.querySelector('span:last-child')!.replaceChildren(...items.flatMap((x, i) => {
    const a = Object.assign(document.createElement('a'), { href: `/learning/concepts/${encodeURIComponent(x.slug)}`, textContent: x.zh });
    const mark = Object.assign(document.createElement('span'), { className: 'mark' });
    mark.dataset.markOf = x.slug;
    const tasks = document.querySelector<HTMLElement>(`[data-results] [data-mark-of="${CSS.escape(x.slug)}"]`)?.dataset.tasks;
    if (tasks) mark.dataset.tasks = tasks;
    return i ? [' · ', a, mark] : [a, mark];
  }));
  paint();
}
addEventListener('pageshow', recentConcepts);
export {};
