import { describe, expect, it } from 'vitest';
import { mergeReading, reading } from '../src/scripts/reading-core';

describe('reading state', () => {
  it('maps marks saved by earlier versions to read', () => {
    expect(['', 'reading', 'done', 'read', 'explain', 'built'].map((v) => reading(v))).toEqual(['', 'reading', 'done', 'done', 'done', 'done']);
  });
  it('keeps a page read when an older file only had it open', () => {
    expect(mergeReading({ a: 'done', b: 'reading' }, { a: 'reading', b: 'done', c: 'reading' })).toEqual({ a: 'done', b: 'done', c: 'reading' });
  });
});
