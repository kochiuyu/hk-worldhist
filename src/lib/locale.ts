import type { Locale } from './types';

export function currentLocale(astroLocale: string | undefined): Locale {
  if (astroLocale === 'zh-hk' || astroLocale === 'zh-HK') return 'zh-HK';
  if (astroLocale === 'zh-cn' || astroLocale === 'zh-CN') return 'zh-CN';
  return 'en';
}
