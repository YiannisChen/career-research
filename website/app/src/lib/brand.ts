import fs from 'node:fs';
import path from 'node:path';
import * as icons from 'simple-icons';

const bySlug = new Map(Object.values(icons).map((i) => [i.slug, i]));
/** Company slugs whose simple-icons slug differs. */
const ALIAS: Record<string, string> = { 'palo-alto-networks': 'paloaltonetworks', 'tiktok-bytedance': 'tiktok', snap: 'snapchat' };

const dir = path.resolve('public/assets');
const read = <T>(file: string): T => JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
const files = () => read<Record<string, { file: string }>>('logos/sources.json');
export const videos = () => read<Record<string, { publisher?: string; thumb?: string; seconds?: number }>>('thumbs/videos.json');

export type Logo = { kind: 'svg'; path: string; hex: string } | { kind: 'img'; src: string } | { kind: 'letter'; letter: string };

/** Official favicon when one was fetched, else the simple-icons mark, else the initial. */
export function logo(slug: string, name: string): Logo {
  const file = files()[slug]?.file;
  if (file) return { kind: 'img', src: `/assets/logos/${file}` };
  const icon = bySlug.get(ALIAS[slug] ?? slug);
  return icon ? { kind: 'svg', path: icon.path, hex: icon.hex } : { kind: 'letter', letter: name[0] };
}
