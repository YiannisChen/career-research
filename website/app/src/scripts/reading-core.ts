/** Reading state per concept, kept in learning:mastery. Separate from evidence (competency-core). */
export type Reading = '' | 'reading' | 'done';
// 'read', 'explain' and 'built' are marks saved by earlier versions; all were set by hand.
export const reading = (value?: string): Reading => (!value ? '' : value === 'reading' ? 'reading' : 'done');
/** Importing never turns a page marked as read back into one that is only being read. */
export function mergeReading(mine: Record<string, string>, theirs: Record<string, string>) {
  const out = { ...mine };
  for (const [slug, v] of Object.entries(theirs)) if (reading(out[slug]) !== 'done') out[slug] = v;
  return out;
}
