import fs from 'node:fs';
import path from 'node:path';
import type { APIRoute } from 'astro';
import { products, ROOT } from '../../lib/data';

const TYPES: Record<string, string> = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.gif': 'image/gif' };

/** The repository's own screenshots under products/<slug>/images/. */
export function getStaticPaths() {
  return products().flatMap((p) => {
    const dir = path.join(ROOT, 'products', p.slug, 'images');
    return (fs.existsSync(dir) ? fs.readdirSync(dir) : []).filter((f) => TYPES[path.extname(f)]).map((f) => ({ params: { path: `${p.slug}/images/${f}` } }));
  });
}
export const GET: APIRoute = ({ params }) =>
  new Response(new Uint8Array(fs.readFileSync(path.join(ROOT, 'products', params.path!))), { headers: { 'Content-Type': TYPES[path.extname(params.path!)] } });
