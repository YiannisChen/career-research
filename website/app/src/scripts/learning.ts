/** Learning hub: "currently studying" marks, recently opened, search and local links. All state stays in this browser. */
interface Item { id: string; name: string; url: string }
const read = <T>(key: string, fallback: T): T => {
  try { return JSON.parse(localStorage.getItem(key) ?? '') as T; } catch { return fallback; }
};
const write = (key: string, value: unknown) => localStorage.setItem(key, JSON.stringify(value));

const home = document.querySelector<HTMLElement>('[data-home]');
const activeList = document.querySelector<HTMLElement>('[data-active]');
// The plan (learning-plan.yaml) comes from the site; the browser stores only what was added or removed,
// so editing the plan still reaches a reader who has starred things.
const planned = () => (document.body.dataset.plan ? (JSON.parse(document.body.dataset.plan) as string[]) : []);
const marks = () => read<{ add: string[]; drop: string[] }>('learning:marks', { add: [], drop: [] });
const active = () => {
  const { add, drop } = marks();
  return [...new Set([...planned(), ...add])].filter((id) => !drop.includes(id));
};
// Marks saved by the first version of the hub held the whole list.
const old = read<string[] | null>('learning:active', null);
if (old && planned().length) {
  write('learning:marks', { add: old.filter((id) => !planned().includes(id)), drop: planned().filter((id) => !old.includes(id)) });
  localStorage.removeItem('learning:active');
}
function toggle(id: string) {
  const { add, drop } = marks();
  const on = active().includes(id);
  write('learning:marks', on
    ? { add: add.filter((x) => x !== id), drop: [...drop.filter((x) => x !== id), id] }
    : { add: [...add.filter((x) => x !== id), id], drop: drop.filter((x) => x !== id) });
}

function paint() {
  const on = new Set(active());
  for (const b of document.querySelectorAll<HTMLButtonElement>('[data-star]')) {
    const marked = on.has(b.dataset.star!);
    b.setAttribute('aria-pressed', String(marked));
    b.textContent = marked ? '★' : '☆';
    b.title = marked ? '取消正在学' : '标为正在学';
  }
  if (!activeList || !home) return;
  // Cards are cloned from the full library so there is one source for their content.
  const cards = [...on].flatMap((id) => {
    const card = home.querySelector(`[data-library] [data-id="${CSS.escape(id)}"]`);
    if (card) return [card.cloneNode(true) as HTMLElement];
    const lab = read<Record<string, Item>>('learning:labs', {})[id] ?? JSON.parse(activeList.dataset.labs ?? '{}')[id];
    if (!lab) return [];
    const li = document.createElement('li');
    li.className = 'lib';
    const a = Object.assign(document.createElement('a'), { className: 'lib-name', href: lab.url, textContent: lab.name });
    const star = Object.assign(document.createElement('button'), { type: 'button', className: 'star', textContent: '★' });
    star.dataset.star = id;
    star.setAttribute('aria-pressed', 'true');
    star.setAttribute('aria-label', `取消：${lab.name}`);
    const mid = document.createElement('div');
    mid.append(a);
    li.append(Object.assign(document.createElement('span'), { className: 'lib-icon', textContent: 'L' }), mid, star);
    return [li];
  });
  activeList.replaceChildren(...cards);
  home.querySelector<HTMLElement>('[data-active-empty]')!.hidden = cards.length > 0;
}

document.addEventListener('click', (e) => {
  const target = e.target as Element;
  const star = target.closest<HTMLButtonElement>('[data-star]');
  if (star) {
    const id = star.dataset.star!;
    toggle(id);
    const lab = star.closest('.lab-card')?.querySelector<HTMLAnchorElement>('h3 a');
    if (lab) write('learning:labs', { ...read('learning:labs', {}), [id]: { id, name: `Lab：${lab.textContent}`, url: lab.getAttribute('href')! } });
    paint();
    return;
  }
  const link = target.closest<HTMLAnchorElement>('a[data-open]');
  if (link) {
    const id = link.dataset.id ?? link.closest<HTMLElement>('[data-id]')?.dataset.id ?? link.href;
    const item = { id, name: link.textContent!.trim(), url: link.getAttribute('href')! };
    write('learning:recent', [item, ...read<Item[]>('learning:recent', []).filter((x) => x.id !== id)].slice(0, 5));
  }
});

function recent() {
  const box = home?.querySelector<HTMLElement>('[data-recent]');
  if (!box) return;
  const items = read<Item[]>('learning:recent', []);
  box.hidden = items.length === 0;
  box.querySelector('span')!.replaceChildren(...items.flatMap((item, i) => {
    const a = Object.assign(document.createElement('a'), { href: item.url, textContent: item.name });
    if (item.url.startsWith('http')) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
    return i ? [' · ', a] : [a];
  }));
}
addEventListener('pageshow', () => { paint(); recent(); });
addEventListener('storage', () => { paint(); recent(); });

// Home search swaps the hub for matching cards.
if (home) {
  const input = home.querySelector<HTMLInputElement>('[data-search]')!;
  const run = () => {
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    for (const card of home.querySelectorAll<HTMLElement>('[data-library] [data-entry]')) {
      card.hidden = !words.every((w) => card.dataset.text!.includes(w));
      if (!card.hidden) n++;
    }
    home.querySelector<HTMLElement>('[data-browse]')!.hidden = words.length > 0;
    home.querySelector<HTMLElement>('[data-results]')!.hidden = words.length === 0;
    home.querySelector('[data-count]')!.textContent = String(n);
  };
  input.addEventListener('input', run);
  run();
}

// Category page: search, depth and type filters, kept in the URL.
const catalog = document.querySelector<HTMLElement>('[data-catalog]');
if (catalog) {
  const input = catalog.querySelector<HTMLInputElement>('[data-search]')!;
  const type = catalog.querySelector<HTMLSelectElement>('[data-type-filter]')!;
  const levels = [...catalog.querySelectorAll<HTMLInputElement>('[data-level-filter]')];
  const params = new URLSearchParams(location.search);
  input.value = params.get('q') ?? '';
  type.value = params.get('type') ?? '';
  for (const l of levels) l.checked = l.value === (params.get('level') ?? '');
  const opened = new Map([...catalog.querySelectorAll('details')].map((d) => [d, d.open]));
  const apply = () => {
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    const level = levels.find((l) => l.checked)?.value ?? '';
    const filtering = words.length > 0 || !!level || !!type.value;
    let total = 0;
    for (const group of catalog.querySelectorAll<HTMLElement>('[data-group]')) {
      let shown = 0;
      for (const card of group.querySelectorAll<HTMLElement>('[data-entry]')) {
        card.hidden = !words.every((w) => card.dataset.text!.includes(w)) || (!!level && card.dataset.level !== level) || (!!type.value && card.dataset.type !== type.value);
        if (!card.hidden) shown++;
      }
      group.hidden = shown === 0;
      total += shown;
    }
    for (const [d, was] of opened) d.open = filtering || was;
    catalog.querySelector<HTMLElement>('[data-empty]')!.hidden = total > 0;
    const q = new URLSearchParams(Object.entries({ q: input.value, level, type: type.value }).filter(([, v]) => v));
    history.replaceState(history.state, '', `${location.pathname}${q.size ? `?${q}` : ''}${location.hash}`);
  };
  input.addEventListener('input', apply);
  type.addEventListener('change', apply);
  for (const l of levels) l.addEventListener('change', apply);
  apply();
}

// Links the reader adds (cheat sheet, course material) live only in localStorage.
const notes = document.querySelector<HTMLElement>('[data-notes]');
if (notes) {
  const key = `learning:notes:${notes.dataset.notes}`;
  const list = notes.querySelector('[data-note-list]')!;
  const form = notes.querySelector<HTMLFormElement>('[data-note-form]')!;
  const draw = () => list.replaceChildren(...read<{ name: string; url: string }[]>(key, []).map((note, i) => {
    const li = document.createElement('li');
    const a = Object.assign(document.createElement('a'), { textContent: note.name, target: '_blank', rel: 'noopener noreferrer', className: 'ext' });
    if (/^https?:\/\//i.test(note.url)) a.href = note.url;
    const remove = Object.assign(document.createElement('button'), { type: 'button', textContent: '删除', className: 'remove' });
    remove.onclick = () => { write(key, read<unknown[]>(key, []).filter((_, j) => j !== i)); draw(); };
    li.append(a, remove);
    return li;
  }));
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const data = new FormData(form);
    const url = String(data.get('url'));
    if (!/^https?:\/\//i.test(url)) return;
    write(key, [...read<unknown[]>(key, []), { name: String(data.get('name')), url }]);
    form.reset();
    draw();
  });
  draw();
}
export {};
