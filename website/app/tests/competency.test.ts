import { describe, expect, it } from 'vitest';
import { counts, proves, status, today, type Attempt } from '../src/scripts/competency-core';

const a = (date: string, result: Attempt['result'] = 'pass', counted = result === 'pass', task = 'V02'): Attempt =>
  ({ id: date, task, date, mode: 'independent', result, counts: counted });
const line = 'PASS V02 2026-12-28 tests=8/8 solution=0123abcd';
const x = { code: true, answer: '', criteria: false, revealedToday: false };

describe('evidence', () => {
  it('needs independent work and, for code, a full test line for that task', () => {
    expect(proves('V02', line)).toBe(true);
    expect(proves('V03', line)).toBe(false);
    expect(proves('V02', 'PASS V02 2026-12-28 tests=7/8 solution=0123abcd')).toBe(false);
    expect(counts({ task: 'V02', mode: 'independent', result: 'pass', proof: line }, x)).toBe(true);
    expect(counts({ task: 'V02', mode: 'ai', result: 'pass', proof: line }, x)).toBe(false);
    expect(counts({ task: 'V02', mode: 'independent', result: 'pass', proof: line }, { ...x, revealedToday: true })).toBe(false);
    expect(counts({ task: 'V01', mode: 'independent', result: 'pass' }, { ...x, code: false, answer: '短', criteria: true })).toBe(false);
  });

  it('retests after 1, 7 and 21 days; an early repeat does not advance and a failure resets', () => {
    expect(status([a('2026-12-28')])).toMatchObject({ state: 'passed', stage: 1, due: '2026-12-29' });
    expect(status([a('2026-12-28'), a('2026-12-28')])).toMatchObject({ stage: 1 });
    expect(status([a('2026-12-28'), a('2026-12-29'), a('2027-01-05')])).toMatchObject({ stage: 3, due: '2027-01-26' });
    expect(status([a('2026-12-28'), a('2026-12-29'), a('2027-01-05'), a('2027-01-26')])).toMatchObject({ state: 'stable', due: undefined });
    expect(status([a('2026-12-28'), a('2026-12-29'), a('2027-01-05', 'fail')])).toMatchObject({ state: 'failed', stage: 1, due: '2027-01-06' });
    expect(status([a('2026-12-28', 'fail'), a('2026-12-28')])).toMatchObject({ state: 'passed', stage: 1 });
    expect(status([{ ...a('2026-12-28'), mode: 'ai', counts: false }])).toMatchObject({ state: 'practice', stage: 0 });
  });

  it('puts due retests first and opens a week only when the one before has evidence', () => {
    const weeks = [{ id: 1, required: ['V01', 'V02'] }, { id: 2, required: ['V08'] }];
    expect(today(weeks, {}, '2026-12-28')).toMatchObject({ next: 'V01', due: [] });
    const done = { V01: status([a('2026-12-28', 'pass', true, 'V01')]), V02: status([a('2026-12-28')]) };
    const t = today(weeks, done, '2026-12-29');
    expect(t.week?.id).toBe(2);
    expect(t.due).toEqual(['V01', 'V02']);
    expect(t.next).toBe('V08');
  });
});
