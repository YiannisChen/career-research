/** Term popovers, the reader's own mastery marks and the copyable learning prompt. Marks stay in this browser. */
const KEY = 'learning:mastery';
const LABEL: Record<string, string> = { read: '看过', explain: '看过', built: '跟做过' };
const marks = (): Record<string, string> => {
  try { return JSON.parse(localStorage.getItem(KEY) ?? '{}'); } catch { return {}; }
};

function paint() {
  const m = marks();
  for (const el of document.querySelectorAll<HTMLElement>('[data-mark-of]')) el.textContent = LABEL[m[el.dataset.markOf!]] ?? '';
  for (const s of document.querySelectorAll<HTMLSelectElement>('[data-mastery]')) s.value = m[s.dataset.mastery!] ?? '';
  const box = document.querySelector<HTMLTextAreaElement>('[data-prompt]');
  if (box) {
    const known = (JSON.parse(box.dataset.prereqs!) as [string, string][]).map(([slug, name]) => `- ${name}：${LABEL[m[slug]] ?? '没看过或没标记'}`);
    box.value = box.dataset.template!.replace('{{marks}}\n\n', known.length ? `我对前置知识的阅读情况（自报，不代表掌握）：\n${known.join('\n')}\n\n` : '');
  }
}
addEventListener('pageshow', paint);
addEventListener('storage', paint);

document.addEventListener('change', (e) => {
  const s = (e.target as Element).closest<HTMLSelectElement>('[data-mastery]');
  if (!s) return;
  const m = marks();
  if (s.value) m[s.dataset.mastery!] = s.value; else delete m[s.dataset.mastery!];
  localStorage.setItem(KEY, JSON.stringify(m));
  paint();
});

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
document.querySelector<HTMLInputElement>('[data-core-only]')?.addEventListener('change', (e) => {
  document.querySelector('main')!.classList.toggle('core-only', (e.target as HTMLInputElement).checked);
});

// On a concept page, show the path the reader came from (?path=) in the tree and the next/previous links.
const page = document.querySelector<HTMLElement>('[data-concept]');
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
    return i ? [' · ', a] : [a];
  }));
}
addEventListener('pageshow', recentConcepts);
export {};
