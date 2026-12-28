import { defineConfig } from 'astro/config';

export default defineConfig({
  site: process.env.PAISA_WAISA_SITE || undefined,
  base: process.env.PAISA_WAISA_BASE_PATH || '/',
  srcDir: './site/src',
  publicDir: './site/public',
  output: 'static',
  trailingSlash: 'always',
});
