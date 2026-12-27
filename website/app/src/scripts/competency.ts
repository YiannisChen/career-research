/** Task pages, task lists and the records page. Everything stays in this browser. */
import { counts, due, label, status, type Attempt, type Status } from './competency-core';

const read = <T>(key: string, fallback: T): T => {
  try { return JSON.parse(localStorage.getItem(key) ?? '') as T; } catch { return fallback; }
};
const write = (key: string, value: unknown) => localStorage.setItem(key, JSON.stringify(value));
const attempts = () => read<Attempt[]>('learning:attempts', []);
const statuses = () => {
  const by: Record<string, Attempt[]> = {};
  for (const a of attempts()) (by[a.task] ??= []).push(a);
  return Object.fromEntries(Object.entries(by).map(([task, list]) => [task, status(list)])) as Record<string, Status>;
};
const day = () => new Date().toLocaleDateString('sv');
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, props: Partial<HTMLElementTagNameMap[K]> = {}) => Object.assign(document.createElement(tag), props);

function paintStates() {
  const all = statuses();
  for (const node of document.querySelectorAll<HTMLElement>('[data-state-of]')) {
    const s = all[node.dataset.stateOf!];
    node.textContent = s ? label(s) : '';
  }
}

/** On the hub, one line and only when something is due. */
function paintDue() {
  const box = document.querySelector<HTMLElement>('[data-due]');
  if (!box) return;
  const n = due(statuses(), day()).length;
  box.hidden = n === 0;
  box.querySelector('a')!.textContent = `有 ${n} 个练习到了复测时间 →`;
}

function paintRecords() {
  const list = document.querySelector<HTMLElement>('[data-attempts]');
  if (!list) return;
  const titles = JSON.parse(list.dataset.attempts!) as Record<string, string>;
  const all = statuses();
  const now = due(all, day());
  const ids = [...now, ...Object.keys(all).filter((id) => !now.includes(id)).sort()].filter((id) => titles[id]);
  list.replaceChildren(...ids.map((id) => {
    const li = el('li');
    li.append(el('a', { href: `/learning/tasks/${id}`, textContent: `${id} ${titles[id]}` }),
      el('p', { className: 'small muted', textContent: `${now.includes(id) ? '到期 · ' : ''}${label(all[id])}` }));
    if (all[id].gap) li.append(el('p', { className: 'small', textContent: `缺口：${all[id].gap}` }));
    return li;
  }));
  document.querySelector<HTMLElement>('[data-attempts-empty]')!.hidden = ids.length > 0;
}

const task = document.querySelector<HTMLElement>('[data-task]');
if (task) {
  const id = task.dataset.task!;
  const code = !!task.dataset.code;
  const answer = task.querySelector<HTMLTextAreaElement>('[data-answer]')!;
  const rubric = task.querySelector<HTMLElement>('[data-rubric]')!;
  const form = task.querySelector<HTMLFormElement>('[data-record]')!;
  const note = task.querySelector<HTMLElement>('[data-task-note]')!;
  const drafts = () => read<Record<string, string>>('learning:drafts', {});
  answer.value = drafts()[id] ?? '';
  answer.addEventListener('input', () => write('learning:drafts', { ...drafts(), [id]: answer.value }));

  const revealed = () => read<Record<string, { date: string; answered: boolean }>>('learning:revealed', {})[id];
  task.querySelector('[data-reveal]')!.addEventListener('click', () => {
    // Writing first keeps the attempt eligible; looking first means nothing counts today.
    const answered = code || answer.value.trim().length >= 40;
    if (!answered && !confirm('还没写作答。现在看要点，今天这道题不会计为独立完成。')) return;
    if (code && !confirm('看参考要点后，今天再提交的通过不计为独立完成。')) return;
    write('learning:revealed', { ...read('learning:revealed', {}), [id]: { date: day(), answered: code ? false : answered } });
    rubric.hidden = false;
  });
  task.querySelector('[data-grade]')!.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(task.dataset.grading!.replace('{{answer}}', () => answer.value || '（还没写）'));
      note.textContent = '已复制，粘贴给 Claude 或 ChatGPT。它的点评不会改变这里的记录。';
    } catch { note.textContent = '复制失败，请手动复制作答。'; }
  });

  const history = () => {
    const mine = attempts().filter((a) => a.task === id);
    task.querySelector('[data-task-status]')!.textContent = `当前：${label(status(mine))}`;
    const MODE = { independent: '独立', open: '查资料', ai: 'AI 辅助' };
    const RESULT = { pass: '通过', partial: '部分通过', fail: '没过' };
    task.querySelector('[data-history]')!.replaceChildren(...mine.slice().reverse().map((a) =>
      el('li', { textContent: `${a.date} · ${MODE[a.mode]} · ${RESULT[a.result]} · ${a.counts ? '计入证据' : '不计入'}${a.gap ? ` · ${a.gap}` : ''}` })));
  };
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const data = new FormData(form);
    const a = { task: id, mode: data.get('mode') as Attempt['mode'], result: data.get('result') as Attempt['result'], proof: String(data.get('proof') ?? ''), gap: String(data.get('gap') ?? '').trim() };
    const seen = revealed();
    const criteria = form.querySelector<HTMLInputElement>('[data-accept]')?.checked ?? false;
    const revealedToday = seen?.date === day() && !seen.answered;
    const ok = counts(a, { code, answer: answer.value, criteria, revealedToday });
    write('learning:attempts', [...attempts(), { ...a, id: new Date().toISOString(), date: day(), counts: ok }]);
    const why = ok ? '已计入证据。' : a.result !== 'pass' || a.mode !== 'independent' ? '已记录。这次不计入独立证据。'
      : revealedToday ? '已记录，但今天先看过参考，不计入。' : code ? '已记录，但测试通过行不对，不计入。' : '已记录，但要先写作答（至少 40 字）并勾选对照过通过标准才计入。';
    task.querySelector('[data-record-note]')!.textContent = why;
    form.reset();
    history();
  });
  addEventListener('pageshow', history);
}

const paint = () => { paintStates(); paintDue(); paintRecords(); paintConcept(); };
function paintConcept() {
  const box = document.querySelector<HTMLElement>('[data-evidence]');
  if (!box) return;
  const all = statuses();
  const ids = JSON.parse(box.dataset.evidence!) as string[];
  const n = ids.filter((i) => (all[i]?.stage ?? 0) > 0).length;
  box.querySelector('[data-evidence-summary]')!.textContent = n ? `已独立通过 ${n} 个` : '';
}
addEventListener('pageshow', paint);
addEventListener('storage', paint);
