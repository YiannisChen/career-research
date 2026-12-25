import { placement, teamOf } from './data';
import type { Job, Product } from './types';

/** data-mapping.md §5, seen from a product page. A pool job is related by capability only. */
export function relationToProduct(job: Job, product: Product): { label: string; note?: string; kind: 'named' | 'team' | 'skills' } {
  const team = teamOf(job.job_id);
  const at = placement(product.id);
  if (team?.basis === 'named') return { kind: 'named', label: '岗位描述点名了它' };
  if (team?.basis === 'team' && at && team.segment === at.segment.slug && team.category === at.category.slug)
    return { kind: 'team', label: '这个团队做这类产品' };
  return { kind: 'skills', label: '练到的能力相关', note: team?.basis === 'pool' ? '录用后匹配团队' : undefined };
}
