import chapters from '../data/textbook.json';
import type { Locale } from './types';

export const lessons = chapters;
export type Lesson = typeof lessons[number];
export const pathFor = (item: Lesson) => 'senior/'+item.unit+'/'+item.id.split('-')[1];
export const lessonPaths = () => lessons.map(item=>({params:{unit:item.unit,part:item.id.split('-')[1]},props:{item}}));
type Reading = Record<Locale, {
  title:string;
  link:string;
  revision:string;
  paragraphs:{text:string; breakBefore:boolean}[];
}>;
const sources = import.meta.glob<Reading[]>('../data/book/*.json',{import:'default'});
export async function getReadings(id:string,locale:Locale) {
  const data = await sources['../data/book/'+id+'.json']();
  return data.map(item=>item[locale]);
}

export const measures:Record<string,[string,string]>={
  P:['population','HYDE (2023), Gapminder (2022), UN WPP (2024)'],
  L:['life-expectancy','Riley (2005), Zijdeman et al. (2015), HMD (2025), UN WPP (2024)'],
  G:['gdp-per-capita-maddison-project-database','Bolt & van Zanden, Maddison Project Database 2023']
};
