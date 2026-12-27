const root = document.documentElement;

document.querySelector('[data-theme-toggle]')?.addEventListener('click', () => {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = dark ? 'light' : 'dark';
  localStorage.setItem('theme', root.dataset.theme);
});

/** Open every <details> around the target of the URL hash, then scroll to it. */
function reveal() {
  const id = decodeURIComponent(location.hash.slice(1));
  const target = id && document.getElementById(id);
  if (!target) return;
  if (target instanceof HTMLDetailsElement) target.open = true;
  for (let el = target.parentElement; el; el = el.parentElement) if (el instanceof HTMLDetailsElement) el.open = true;
  target.scrollIntoView();
}
addEventListener('hashchange', reveal);
reveal();

addEventListener('beforeprint', () => document.querySelectorAll('details').forEach((d) => (d.open = true)));

// Diagrams and screenshots open in a dialog; Esc or a click closes it.
const box = document.querySelector<HTMLDialogElement>('.lightbox')!;
const enlarge = (el: Element) => {
  const source = el.querySelector('svg, img')!.cloneNode(true) as HTMLElement | SVGElement;
  source.removeAttribute('loading');
  box.querySelector('div')!.replaceChildren(source);
  box.showModal();
};
document.addEventListener('click', (e) => {
  const el = (e.target as Element).closest('.zoomable');
  if (!el || e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  enlarge(el);
});
document.addEventListener('keydown', (e) => { if (e.key === 'Enter' && (e.target as Element).matches('.diagram')) enlarge(e.target as Element); });
box.addEventListener('click', (e) => { if (e.target === box || (e.target as Element).closest('[data-close]')) box.close(); });

// Third-party media is created only after a click.
document.addEventListener('click', (event) => {
  const slot = (event.target as HTMLElement).closest('button')?.closest<HTMLElement>('[data-media]');
  if (!slot) return;
  const { media, src = '', alt = '' } = slot.dataset;
  let el: HTMLElement;
  if (media === 'youtube') {
    const frame = document.createElement('iframe');
    frame.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(src)}?autoplay=1`;
    frame.title = alt;
    frame.allow = 'autoplay; encrypted-media; fullscreen';
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    el = frame;
  } else {
    const img = document.createElement('img');
    img.src = src;
    img.alt = alt;
    img.onerror = () => { img.replaceWith(Object.assign(document.createElement('a'), { href: src, textContent: `图片加载失败：${alt}` })); };
    el = img;
  }
  if (slot.classList.contains('frame')) slot.replaceChildren(el);
  else slot.querySelector('button')!.replaceWith(el);
});

// Highlight the current section in the right-hand table of contents.
const links = new Map([...document.querySelectorAll<HTMLAnchorElement>('.toc a')].map((a) => [a.hash.slice(1), a]));
if (links.size) {
  const sections = [...links.keys()].map((id) => document.getElementById(id)).filter((el): el is HTMLElement => !!el);
  const update = () => {
    const current = sections.filter((s) => s.getBoundingClientRect().top < 120).pop() ?? sections[0];
    links.forEach((a, id) => a.toggleAttribute('aria-current', id === current?.id));
  };
  addEventListener('scroll', update, { passive: true });
  update();
}
document.querySelector<HTMLSelectElement>('[data-toc-select]')?.addEventListener('change', (e) => {
  location.hash = (e.target as HTMLSelectElement).value;
});

// "Back to list" returns through history when we came from the list, so filters and scroll survive.
document.querySelectorAll<HTMLAnchorElement>('a[data-back]').forEach((a) =>
  a.addEventListener('click', (e) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0 || !document.referrer) return;
    const from = new URL(document.referrer);
    if (from.origin === location.origin && from.pathname.replace(/\/$/, '') === a.pathname.replace(/\/$/, '')) {
      e.preventDefault();
      history.back();
    }
  }));
// Jumping from one company, product or role to another keeps the current one open in its tab.
// Tabs inside one entity, top navigation, breadcrumbs, sidebars and directory lists stay in place.
const entity = (path: string) => /^\/(companies|products|compare)\/([^/]+)/.exec(path)?.slice(1, 3).join('/');
const context = entity(location.pathname) ?? /^\/(jobs\/[^/]+|strategy|research|learning)/.exec(location.pathname)?.[1] ?? (location.pathname === '/' ? 'learning' : undefined);
if (context) {
  for (const a of document.querySelectorAll<HTMLAnchorElement>('main a[href^="/"]')) {
    if (a.closest('.crumbs, .sidenav, .tabs')) continue;
    // A lab or reading list opened from the library is part of the same reading.
    if (context === 'learning' && /\/(lab|resources)$/.test(a.pathname)) continue;
    const to = entity(a.pathname);
    if (to && to !== context) { a.target = '_blank'; a.rel = 'noopener'; }
  }
}

// Reading pages (path, concept, product) stay open: what they point to opens beside them.
// Navigation (top bar, tabs, chapter tree, breadcrumbs, previous/next) stays in the same tab.
const here = location.pathname;
const reading = /^\/(learning\/(paths|concepts|journeys|tasks)|products)\//.test(here);
if (reading) {
  const product = /^\/products\/[^/]+/.exec(here)?.[0];
  for (const a of document.querySelectorAll<HTMLAnchorElement>('main a[href^="/"]')) {
    if (a.closest('.crumbs, .sidenav, .tabs, .tree-fold, [data-step], [data-switch], .pager')) continue;
    if (product && (a.pathname === product || a.pathname.startsWith(`${product}/`))) continue;
    if (a.pathname === here || /^\/jobs\//.test(a.pathname)) continue;
    a.target = '_blank';
    a.rel = 'noopener';
  }
}

// A role previews in a side panel. Modified clicks and new tabs behave as the browser normally does.
const drawer = document.querySelector<HTMLDialogElement>('.drawer')!;
const panel = drawer.querySelector('.drawer-body')!;
let wanted = '';
document.addEventListener('click', async (e) => {
  const a = (e.target as Element).closest<HTMLAnchorElement>('a[href^="/jobs/"]');
  if (!a || a.target === '_blank' && !a.closest('main') || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.closest('.drawer, .crumbs, .topbar') || !/^\/jobs\/[^/]+\/?$/.test(a.pathname)) return;
  e.preventDefault();
  const href = (wanted = a.pathname);
  try {
    const page = new DOMParser().parseFromString(await (await fetch(href)).text(), 'text/html');
    const detail = page.querySelector('[data-job]');
    if (!detail) throw new Error('no job');
    if (wanted !== href) return;
    for (const link of detail.querySelectorAll('a')) { link.target = '_blank'; link.rel = 'noopener noreferrer'; }
    panel.replaceChildren(document.adoptNode(detail));
    drawer.querySelector<HTMLAnchorElement>('[data-full]')!.href = href;
    if (!drawer.open) drawer.showModal();
    drawer.scrollTop = 0;
  } catch {
    location.href = href;
  }
});
drawer.addEventListener('click', (e) => { if (e.target === drawer || (e.target as Element).closest('[data-close]')) drawer.close(); });
export {};
