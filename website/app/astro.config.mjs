import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://career-research.yannischen.dev',
  output: 'static',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  devToolbar: { enabled: false },
});
