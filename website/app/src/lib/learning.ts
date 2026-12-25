/** The four directions of the resource library. A resource follows its first capability. */
import { db } from './data';
import type { Resource } from './types';

export const DIRECTIONS = [
  { id: 'dsa', name: 'Data Structures & Algorithms', note: '算法题、面试形式和边写边讲。', caps: ['CAP-01', 'CAP-03'] },
  { id: 'python', name: 'Python & Coding', note: '写类、测试、调试，核验 AI 写的代码。', caps: ['CAP-02', 'CAP-04'] },
  { id: 'cs', name: 'CS Fundamentals', note: '数据库、事务、操作系统、网络与分布式基础。', caps: ['CAP-11', 'CAP-12'] },
  { id: 'projects', name: 'Projects & AI Systems', note: '可靠后端、权限、评测、可观测性、系统设计，以及产品 Lab。', caps: ['CAP-05', 'CAP-06', 'CAP-07', 'CAP-08', 'CAP-09', 'CAP-10', 'CAP-13'] },
] as const;
export type Direction = (typeof DIRECTIONS)[number];

// Where the first capability would file a resource in the wrong place.
const OVERRIDE: Record<string, Direction['id']> = { 'RES-GEN-03': 'python' };

/** General and company-wide resources. Product resources stay with their product. */
export function libraryOf(direction: Direction): { capability?: { id: string; name: string }; items: Resource[] }[] {
  const { index } = db();
  const all = Object.values(index.resources).filter((r) => !r.product_id) as (Resource & { capabilities?: string[] })[];
  const home = (r: (typeof all)[number]) => OVERRIDE[r.id] ?? DIRECTIONS.find((d) => (d.caps as readonly string[]).includes(r.capabilities?.[0] ?? ''))?.id ?? 'projects';
  const mine = all.filter((r) => home(r) === direction.id);
  const groups = direction.caps.map((id) => ({ capability: index.capabilities[id], items: mine.filter((r) => r.capabilities?.[0] === id && !OVERRIDE[r.id]) }));
  const rest = mine.filter((r) => !groups.some((g) => g.items.includes(r)));
  return [...groups, { capability: undefined, items: rest }].filter((g) => g.items.length || g.capability);
}

export const labs = () => {
  const { index } = db();
  return Object.values(index.labs).filter((l) => l.page.endsWith('/lab.md')).map((lab) => ({ lab, product: index.products[lab.product_id] }));
};
