import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://career-research.yiannischen.dev',
  output: 'static',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  devToolbar: { enabled: false },
});
