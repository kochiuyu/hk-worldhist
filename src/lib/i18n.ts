import type { Locale, Localized } from './types';

export const LOCALE_PATH: Record<Locale, string> = {
  en: '',
  'zh-HK': 'zh-hk',
  'zh-CN': 'zh-cn',
};

export const HTML_LANG: Record<Locale, string> = {
  en: 'en',
  'zh-HK': 'zh-HK',
  'zh-CN': 'zh-CN',
};

export const LOCALE_LABEL: Record<Locale, string> = {
  en: 'English',
  'zh-HK': '繁體中文',
  'zh-CN': '简体中文',
};

export const STORAGE_KEY = 'hk-worldhist-locale';

export function t(value: Localized, locale: Locale): string {
  return value[locale];
}

export function isLocale(value: string): value is Locale {
  return value === 'en' || value === 'zh-HK' || value === 'zh-CN';
}

export function localeFromPath(pathname: string, base: string): Locale {
  const trimmedBase = base.endsWith('/') ? base.slice(0, -1) : base;
  let rest = pathname.startsWith(trimmedBase) ? pathname.slice(trimmedBase.length) : pathname;
  rest = rest.replace(/^\/+/, '');
  if (rest === 'zh-hk' || rest.startsWith('zh-hk/')) return 'zh-HK';
  if (rest === 'zh-cn' || rest.startsWith('zh-cn/')) return 'zh-CN';
  return 'en';
}

export function stripLocalePrefix(pathname: string, base: string): string {
  const trimmedBase = base.endsWith('/') ? base.slice(0, -1) : base;
  let rest = pathname.startsWith(trimmedBase) ? pathname.slice(trimmedBase.length) : pathname;
  rest = rest.replace(/^\/+/, '').replace(/\/+$/, '');
  if (rest === 'zh-hk' || rest.startsWith('zh-hk/')) {
    rest = rest.slice('zh-hk'.length).replace(/^\/+/, '');
  } else if (rest === 'zh-cn' || rest.startsWith('zh-cn/')) {
    rest = rest.slice('zh-cn'.length).replace(/^\/+/, '');
  }
  return rest;
}

export function withBase(base: string, path: string): string {
  const normalizedBase = base.endsWith('/') ? base : `${base}/`;
  const clean = path.replace(/^\/+/, '');
  return clean ? `${normalizedBase}${clean}` : normalizedBase;
}

export function localeHref(locale: Locale, path: string, base: string): string {
  const prefix = LOCALE_PATH[locale];
  const clean = path.replace(/^\/+/, '').replace(/\/+$/, '');
  const joined = [prefix, clean].filter(Boolean).join('/');
  const href = withBase(base, joined);
  return href.endsWith('/') ? href : `${href}/`;
}
