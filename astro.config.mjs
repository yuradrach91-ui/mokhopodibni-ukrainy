import { defineConfig } from 'astro/config';

export default defineConfig({
  // Адресу й шлях підставляє GitHub Pages під час збірки (див. .github/workflows/deploy.yml),
  // тож після перенесення репозиторію в bryo-ukraine/bryo-ukraine.github.io нічого міняти не треба.
  site: process.env.SITE_ORIGIN || 'https://bryo-ukraine.github.io',
  base: process.env.SITE_BASE || '/',
  i18n: {
    locales: ['uk', 'en'],
    defaultLocale: 'uk',
    routing: { prefixDefaultLocale: false },
  },
  trailingSlash: 'always',
});
