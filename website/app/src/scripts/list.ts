/**
 * Client-side filtering for a server-rendered listing. State lives in the query string;
 * scroll position is kept per URL so that coming back lands in the same place.
 */
const root = document.querySelector<HTMLElement>('[data-list]');
if (root) {
  const items = [...root.querySelectorAll<HTMLElement>('[data-item]')];
  const controls = [...root.querySelectorAll<HTMLInputElement | HTMLSelectElement>('[data-filter]')];
  const size = Number(root.dataset.size);
  const paged = root.dataset.paging === 'pages';
  const count = root.querySelector('[data-count]')!;
  const empty = root.querySelector<HTMLElement>('[data-empty]')!;
  const pager = root.querySelector<HTMLElement>('[data-pager]')!;
  const container = items[0].parentElement!;
  const original = items.slice();
  let page = 1;

  const params = () => new URLSearchParams(location.search);
  const value = (c: HTMLInputElement | HTMLSelectElement) =>
    c instanceof HTMLInputElement && c.type === 'radio' ? (c.checked ? c.value : null) : c.value;

  function restoreControls() {
    const p = params();
    for (const c of controls) {
      const v = p.get(c.name) ?? c.dataset.default ?? '';
      if (c instanceof HTMLInputElement && c.type === 'radio') c.checked = c.value === v;
      else c.value = v;
    }
    page = Number(p.get('page')) || 1;
  }

  function apply() {
    const state: Record<string, string> = {};
    for (const c of controls) { const v = value(c); if (v !== null) state[c.name] = v; }
    const words = (state.q ?? '').toLowerCase().split(/\s+/).filter(Boolean);
    const sorted = state.sort && state.sort !== 'default'
      ? original.slice().sort((a, b) => Number(b.dataset[state.sort]) - Number(a.dataset[state.sort]))
      : original;
    const matches = sorted.filter((el) =>
      words.every((w) => el.dataset.text!.includes(w)) &&
      controls.every((c) => {
        const key = c.name;
        const v = state[key];
        if (['q', 'sort', 'view'].includes(key) || !v || v === 'all') return true;
        return (el.dataset[key] ?? '').split(' ').includes(v);
      }));
    const pages = Math.max(1, Math.ceil(matches.length / size));
    page = Math.min(page, pages);
    const visible = new Set(paged ? matches.slice((page - 1) * size, page * size) : matches.slice(0, page * size));
    for (const el of sorted) { el.hidden = !visible.has(el); container.appendChild(el); }
    count.textContent = String(matches.length);
    empty.hidden = matches.length > 0;
    if (state.view) container.dataset.view = state.view;

    pager.replaceChildren();
    const button = (label: string, to: number, current = false) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = label;
      if (current) b.setAttribute('aria-current', 'page');
      b.onclick = () => { page = to; apply(); if (paged) root!.scrollIntoView(); };
      pager.append(b);
    };
    if (paged && pages > 1) {
      if (page > 1) button('上一页', page - 1);
      for (let i = 1; i <= pages; i++) if (i === 1 || i === pages || Math.abs(i - page) <= 2) button(String(i), i, i === page);
      if (page < pages) button('下一页', page + 1);
    } else if (!paged && page < pages) button(`再显示 ${Math.min(size, matches.length - page * size)} 个`, page + 1);

    const q = new URLSearchParams();
    for (const c of controls) { const v = value(c); if (v !== null && v !== (c.dataset.default ?? '')) q.set(c.name, v); }
    if (page > 1) q.set('page', String(page));
    history.replaceState(history.state, '', `${location.pathname}${q.size ? `?${q}` : ''}`);
  }

  const key = () => `scroll:${location.pathname}${location.search}`;
  restoreControls();
  apply();
  for (const c of controls) c.addEventListener(c instanceof HTMLInputElement && c.type === 'search' ? 'input' : 'change', () => { page = 1; apply(); });
  root.querySelector('[data-reset]')?.addEventListener('click', () => { history.replaceState(null, '', location.pathname); restoreControls(); apply(); });
  addEventListener('pagehide', () => sessionStorage.setItem(key(), String(scrollY)));
  const nav = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined;
  if (nav?.type === 'back_forward') {
    const y = Number(sessionStorage.getItem(key()));
    if (y) requestAnimationFrame(() => scrollTo(0, y));
  }
}
export {};
