/** The rules that turn attempts into evidence. No score and no "mastered" button: only what was shown, and when. */
export interface Attempt {
  id: string; task: string; date: string;
  mode: 'independent' | 'open' | 'ai'; result: 'pass' | 'partial' | 'fail';
  proof?: string; gap?: string; counts: boolean;
}
export type State = 'todo' | 'practice' | 'failed' | 'passed' | 'stable';
export interface Status { state: State; stage: number; due?: string; gap?: string }

/** Days until the next retest after the 1st, 2nd and 3rd counting pass. */
export const INTERVALS = [1, 7, 21];

export function addDays(date: string, days: number) {
  const d = new Date(`${date}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

/** A test line proves a code task only when it names this task and every test passed. */
export function proves(task: string, proof = '') {
  const m = /^PASS (V\d\d) \d{4}-\d\d-\d\d tests=(\d+)\/(\d+) solution=[0-9a-f]{8}$/.exec(proof.trim());
  return !!m && m[1] === task && m[2] === m[3] && m[2] !== '0';
}

/** Whether one attempt is evidence at all. */
export function counts(a: Pick<Attempt, 'task' | 'mode' | 'result' | 'proof'>, x: { code: boolean; answer: string; criteria: boolean; revealedToday: boolean }) {
  if (a.mode !== 'independent' || a.result !== 'pass' || x.revealedToday) return false;
  return x.code ? proves(a.task, a.proof) : x.answer.trim().length >= 40 && x.criteria;
}

export function status(attempts: Attempt[]): Status {
  let stage = 0;
  let due: string | undefined;
  let failed = false;
  let gap: string | undefined;
  for (const a of attempts) {
    if (a.result === 'fail') {
      stage = stage > 0 ? 1 : 0;
      due = addDays(a.date, 1);
      failed = true;
      gap = a.gap || gap;
    } else if (a.counts && (stage === 0 || failed || (due !== undefined && a.date >= due))) {
      stage = failed ? 1 : stage + 1;
      failed = false;
      gap = undefined;
      due = stage > INTERVALS.length ? undefined : addDays(a.date, INTERVALS[stage - 1]);
    } else if (a.gap) gap = a.gap;
  }
  const state: State = failed ? 'failed' : stage === 0 ? (attempts.length ? 'practice' : 'todo') : stage > INTERVALS.length ? 'stable' : 'passed';
  return { state, stage, due, gap };
}

export function label(s: Status) {
  if (s.state === 'todo') return '未做';
  if (s.state === 'practice') return '练过，还没有独立证据';
  if (s.state === 'failed') return `没过，${s.due} 起重做`;
  if (s.state === 'stable') return '独立通过，三次延迟复测都过了';
  return s.stage === 1 ? `独立通过一次，${s.due} 复测` : `复测通过 ${s.stage - 1} 次，下次 ${s.due}`;
}

export interface Week { id: number; required: string[] }
export interface Today { week: Week | undefined; due: string[]; next: string | undefined }
/** Due retests and redos first (at most two), then one new task from the first week still missing evidence. */
export function today(weeks: Week[], all: Record<string, Status>, date: string): Today {
  const due = Object.keys(all).filter((id) => all[id].due && all[id].due! <= date).sort((a, b) => all[a].due!.localeCompare(all[b].due!)).slice(0, 2);
  const passed = (id: string) => (all[id]?.stage ?? 0) > 0;
  const week = weeks.find((w) => !w.required.every(passed));
  const next = week?.required.find((id) => !passed(id) && !due.includes(id) && !(all[id]?.state === 'failed' && all[id].due! > date));
  return { week, due, next };
}
