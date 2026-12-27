import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://kochiuyu.github.io',
  base: '/hk-worldhist',
  trailingSlash: 'always',
  build: {
    format: 'directory',
  },
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'zh-hk', 'zh-cn'],
    routing: {
      prefixDefaultLocale: false,
    },
  },
});
