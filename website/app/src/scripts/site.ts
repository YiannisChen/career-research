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
export {};
