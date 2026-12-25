import type { Job, Resource } from './types';

export const statusLabel = { Open: '开放中', Closed: '已关闭', Unknown: '状态未知' } as const;
export const levelLabel = { Intern: '实习', 'New Grad': 'New Grad' } as const;
export const tierLabel = { intro: '入门', advanced: '进阶', deep: '深度研究' } as const;
export const priorityLabel: Record<string, string> = { P0: '现在练', P1: '随项目练', P2: '按方向加深', P3: '暂不投入' };
export const typeLabel: Record<string, string> = {
  docs: '文档', product: '产品页', paper: '论文', source: '源码', video: '视频', blog: '博客',
  lab: 'Lab', trial: '试用', demo: '演示', walkthrough: '导览', architecture: '架构文章', course: '课程', book: '书', repo: '源码',
};

export const tierOf = (r: Resource): keyof typeof tierLabel =>
  r.tier ?? (r.type === 'docs' || r.type === 'product' ? 'intro' : ['paper', 'source', 'video'].includes(r.type) ? 'deep' : 'advanced');

/** `pick` marks the defaults; without it, the first four by order. */
export function picks(list: Resource[]): Resource[] {
  const marked = list.filter((r) => r.pick);
  return marked.length ? marked : list.slice(0, 4);
}

export function resourceNotes(r: Resource): string[] {
  const notes: string[] = [];
  if (r.verification && ['title-only', 'link-only', 'unverified'].includes(r.verification)) notes.push('还没看过');
  if (r.access === 'paid') notes.push('付费');
  if (r.access === 'free-account') notes.push('需免费账号');
  if (r.experience === 'concept') notes.push('本地概念实验');
  if (r.experience === 'walkthrough') notes.push('导览');
  return notes;
}

export const known = (v?: string) => !!v && v !== 'Unknown';
// Job-board bucket names that say nothing about the team.
export const teamName = (v?: string) => (known(v) && v !== 'studentprograms' ? v! : '');
export const list = (v?: string) => (known(v) ? v!.split(';').map((s) => s.trim()).filter(Boolean) : []);

/** Open first, then title. */
export const byStatus = (a: Job, b: Job) =>
  Number(a.status !== 'Open') - Number(b.status !== 'Open') || a.company.localeCompare(b.company) || a.title.localeCompare(b.title);
