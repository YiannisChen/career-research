import { mergeReading } from './reading-core';

/** Own notes per concept, and export/import of everything this site keeps in localStorage. */
interface Note { note?: string; questions?: string; links?: string; title?: string }
const KEY = 'learning:concept-notes';
const read = <T>(key: string, fallback: T): T => {
  try { return JSON.parse(localStorage.getItem(key) ?? '') as T; } catch { return fallback; }
};
const notes = () => read<Record<string, Note>>(KEY, {});
const lines = (text = '') => text.split('\n').map((x) => x.trim()).filter(Boolean);

function linkItem(url: string) {
  const li = document.createElement('li');
  if (/^https?:\/\//i.test(url)) li.append(Object.assign(document.createElement('a'), { href: url, textContent: url, target: '_blank', rel: 'noopener noreferrer', className: 'ext' }));
  else li.textContent = url;
  return li;
}

const box = document.querySelector<HTMLDetailsElement>('[data-notes-for]');
if (box) {
  const slug = box.dataset.notesFor!;
  const fields = [...box.querySelectorAll<HTMLTextAreaElement>('[data-field]')];
  const paint = () => {
    const n = notes()[slug] ?? {};
    box.querySelector('[data-note-state]')!.textContent = n.note || n.questions || n.links ? '（已记录）' : '';
    box.querySelector('[data-note-links]')!.replaceChildren(...lines(n.links).map(linkItem));
  };
  const fill = () => { for (const f of fields) f.value = notes()[slug]?.[f.dataset.field as keyof Note] ?? ''; paint(); };
  box.addEventListener('input', () => {
    const all = notes();
    const n: Note = Object.fromEntries(fields.map((f) => [f.dataset.field, f.value]).filter(([, v]) => v));
    if (Object.keys(n).length) all[slug] = { ...n, title: document.querySelector('h1')!.textContent! };
    else delete all[slug];
    localStorage.setItem(KEY, JSON.stringify(all));
    paint();
  });
  addEventListener('pageshow', fill);
}

const list = document.querySelector<HTMLElement>('[data-records]');
if (list) {
  const draw = () => {
    const rows = Object.entries(notes()).map(([slug, n]) => {
      const li = document.createElement('li');
      li.append(Object.assign(document.createElement('a'), { href: `/learning/concepts/${encodeURIComponent(slug)}`, textContent: n.title ?? slug }));
      for (const q of lines(n.questions)) li.append(Object.assign(document.createElement('p'), { className: 'small', textContent: `未解决：${q}` }));
      if (n.links) {
        const ul = Object.assign(document.createElement('ul'), { className: 'small' });
        ul.append(...lines(n.links).map(linkItem));
        li.append(ul);
      }
      return li;
    });
    list.replaceChildren(...rows);
    document.querySelector<HTMLElement>('[data-records-empty]')!.hidden = rows.length > 0;
  };
  addEventListener('pageshow', draw);

  document.querySelector('[data-export]')!.addEventListener('click', () => {
    const data = Object.fromEntries(Object.keys(localStorage).filter((k) => k.startsWith('learning:')).map((k) => [k, localStorage.getItem(k)!]));
    const url = URL.createObjectURL(new Blob([JSON.stringify({ version: 1, data }, null, 2)], { type: 'application/json' }));
    const a = Object.assign(document.createElement('a'), { href: url, download: `career-learning-${new Date().toISOString().slice(0, 10)}.json` });
    a.click();
    URL.revokeObjectURL(url);
  });

  const state = document.querySelector<HTMLElement>('[data-import-state]')!;
  document.querySelector<HTMLInputElement>('[data-import]')!.addEventListener('change', async (e) => {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;
    try {
      const { version, data } = JSON.parse(await file.text());
      if (version !== 1 || typeof data !== 'object') throw new Error('format');
      const entries = Object.entries(data as Record<string, unknown>).filter(([k, v]) => k.startsWith('learning:') && typeof v === 'string') as [string, string][];
      for (const [key, value] of entries) {
        const incoming = JSON.parse(value);
        // Per-concept records merge so that importing an older file does not drop newer pages; the file wins on the same page.
        const merge = key === KEY || key === 'learning:drafts' || key === 'learning:revealed';
        const next = key === 'learning:attempts'
          ? [...new Map([...read<{ id: string }[]>(key, []), ...(incoming as { id: string }[])].map((a) => [a.id, a])).values()].sort((a, b) => a.id.localeCompare(b.id))
          : key === 'learning:mastery' ? mergeReading(read(key, {}), incoming)
          : merge ? { ...read(key, {}), ...incoming } : incoming;
        localStorage.setItem(key, JSON.stringify(next));
      }
      state.textContent = `已导入 ${entries.length} 项`;
      dispatchEvent(new PageTransitionEvent('pageshow'));
    } catch {
      state.textContent = '文件格式不对，没有导入';
    }
    input.value = '';
  });
}
export {};
