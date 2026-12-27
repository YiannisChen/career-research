export interface Company { id: string; slug: string; name: string; industry: string; site?: string; docs?: string; blog?: string; aliases?: string[]; report: string; products: string[]; segments: string[]; resources: string[] }
export interface EntryLink { kind: string; label: string; url: string; account?: string; note?: string }
export interface Screenshot { file?: string; url?: string; source?: string; caption: string }
export interface Product { aliases?: string[];
  id: string; slug: string; name: string; company_id: string; company: string; summary: string;
  official_url?: string; demo_url?: string; screenshots?: Screenshot[]; entry_links?: EntryLink[];
  related_jobs?: string[]; labs?: string[]; checked?: string; page: string;
}
export interface Lab {
  id: string; product_id: string; title: string; hours: number; cost: string; account_required: boolean;
  experience: string; runs: string; page: string; verified_on?: string; verified_platforms?: string[];
}
export interface Resource {
  id: string; order?: number; title: string; url: string; type: string; tier?: 'intro' | 'advanced' | 'deep'; pick?: boolean;
  teaches?: string; why?: string; access?: string; minutes?: number | null; verification?: string; experience?: string;
  checked?: string; product_id?: string; company_id?: string; segment?: string | null;
}
export interface Capability { concepts: string[]; id: string; name: string; priority: string; why: string; practice: string; evidence: string; products: string[]; resources: string[]; problems: string[]; skills: string[] }
export interface CategoryProduct { slug: string; id?: string; name: string; one_liner: string; official_url?: string; competitors?: string[] }
export interface Category { slug: string; name: string; engineering: string; problems: string[]; capabilities: string[]; products: CategoryProduct[] }
export interface Segment {
  id: string; company_id: string; dashboard_id?: string; slug: string; order: number; name: string; summary: string;
  users: string; payers: string; value: string; revenue_model: string; moat: string; competitors: string[];
  figures: { text: string; source: string; checked: string }[]; categories: Category[];
}
export interface Team { company_id: string; name: string; segment: string | null; category: string | null; basis: 'named' | 'team' | 'pool' | 'unknown'; jobs: string[] }
export interface Comparison { id: string; slug: string; title: string; source_page: string; items: { name: string; product?: string }[]; rows: { dimension: string; cells: string[] }[] }
export interface RoadmapMonth { month: string; label: string; coding?: string; systems?: string; agentic?: string; refs?: string[]; project?: string | null; opensource?: string | null; gate?: string[] }
export interface Concept {
  slug: string; title: string; zh: string; kind: 'lesson' | 'term'; short: string; importance: 'core' | 'useful' | 'background';
  difficulty: 1 | 2 | 3; depth: 'L1' | 'L2' | 'L3' | 'L4'; depth_why: string; prerequisites: string[]; related: string[];
  capabilities: string[]; refs: string[]; sources: string[]; checked: string; page: string;
  unlocks: string[]; modules: string[]; products: string[];
}
export interface PathModule { id: string; title: string; question: string; concepts: string[]; deep: string[]; stage: string; skip_check: { q: string; a: string }[] }
export interface LearningPath { id: string; title: string; goal: string; category: string; order: number; library: string[]; products: string[]; modules: PathModule[]; later?: string[] }
export interface ProductProblems {
  product: string; plain: string; path: string;
  problems: { q: string; concepts: string[]; basis: 'public' | 'inference'; later?: string }[];
}
export interface Task {
  id: string; title: string; level: 'recognition' | 'understanding' | 'implementation' | 'diagnosis' | 'judgment'; kind: string; minutes: number;
  concepts: string[]; do: string; independent: string; ai_ok: string; accept: string[]; answer: string; code?: boolean;
}
export interface Week { id: number; title: string; goal: string; focus: string; required: string[]; optional: string[]; gate: string }
export interface Journey {
  kind?: string; competencies?: string[]; independent?: string[]; ai_allowed?: string[]; acceptance?: string[]; failures?: string[]; decisions?: string[];
  id: string; title: string; goal: string; roles: string[]; products: string[];
  steps: { title: string; problem: string; concepts: string[]; build: string; verify: string }[];
}
export interface Index {
  tasks: Record<string, Task>;
  priorities: { p0: string[]; p1: string[] };
  plan: { start: string; rules: string[]; weeks: Week[] };
  journeys: Record<string, Journey>;
  concepts: Record<string, Concept>;
  paths: Record<string, LearningPath>;
  product_problems: ProductProblems[];
  companies: Record<string, Company>;
  products: Record<string, Product>;
  labs: Record<string, Lab>;
  resources: Record<string, Resource>;
  capabilities: Record<string, Capability>;
  skills: Record<string, { id: string; name: string }>;
  problems: Record<string, { id: string; business: string; engineering: string; barrier: string }>;
  roles: Record<string, { tier: string; job_id: string; label: string }>;
  projects: Record<string, { id: string; name: string }>;
  roadmap: { hours_per_week: number; products: { id: string; tier: 'core' | 'elective'; why: string }[]; months: RoadmapMonth[] };
  segments: Record<string, Segment>;
  teams: Team[];
  comparisons: Record<string, Comparison>;
}
export interface Job {
  job_id: string; company: string; level: 'Intern' | 'New Grad'; title: string; team: string; loc: string; cycle: string;
  status: 'Open' | 'Closed' | 'Unknown'; accessed: string; duty: string; grad: string; degree_group: string; sponsorship: string;
  pay: string; skills_req: string; skills_pref: string; skills_resp: string; theme: string; role: string; hiring: string; url: string; product?: string;
}
