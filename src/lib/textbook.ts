import chapters from '../data/textbook.json';
import type { Locale, Localized } from './types';

export const lessons = chapters;
export type Lesson = typeof lessons[number];
export const pathFor = (item: Lesson) => 'senior/'+item.unit+'/'+item.id.split('-')[1];
export const lessonPaths = () => lessons.map(item=>({params:{unit:item.unit,part:item.id.split('-')[1]},props:{item}}));
type Reading = {
  topic: string;
  paragraphs: Localized[];
  further: Localized;
  document?: {label: Localized; link: string};
};
const sources = import.meta.glob<Reading[]>('../data/book/*.json', {import:'default'});
export async function getReadings(id: string, locale: Locale) {
  const data = await sources['../data/book/'+id+'.json']();
  return data.map(({paragraphs, further, document}) => ({
    paragraphs: paragraphs.map(text => text[locale]),
    further: further[locale],
    document: document && {label: document.label[locale], link: document.link}
  }));
}

export const measures:Record<string,[string,string]>={
  P:['population','HYDE (2023), Gapminder (2022), UN WPP (2024)'],
  L:['life-expectancy','Riley (2005), Zijdeman et al. (2015), HMD (2025), UN WPP (2024)'],
  G:['gdp-per-capita-maddison-project-database','Bolt & van Zanden, Maddison Project Database 2023']
};

// Work from the displayed series. Keep unrounded values for the verdict.
export function compareSeries(item:Lesson,locale:Locale) {
  const number = (x:number) => x.toLocaleString(locale,{maximumFractionDigits:3});
  const places = item.places.slice(0,2);
  const byYear = item.comparison==='gap' || item.comparison==='ratio';
  const results = [0,1].map(i=>{
    const values = places[i].values;
    const label = byYear ? String(item.years[i ? item.years.length-1 : 0]) : places[i].label[locale];
    const first=values[0], last=values[values.length-1];
    const [a,b] = places.map(p=>p.values[i ? p.values.length-1 : 0]);
    switch (item.comparison) {
      case 'gap':
        return {label,value:Math.abs(a-b),formula:'|'+number(a)+' − '+number(b)+'|'};
      case 'ratio':
        return {label,value:a/b,formula:number(a)+' ÷ '+number(b)};
      case 'range':
        return {label,value:Math.max(...values)-Math.min(...values),formula:number(Math.max(...values))+' − '+number(Math.min(...values))};
      case 'delta':
        return {label,value:last-first,formula:number(last)+' − '+number(first)};
      case 'percent':
        return {label,value:100*(last-first)/first,formula:'('+number(last)+' − '+number(first)+') ÷ '+number(first)+' × 100'};
      default: throw new Error('Unknown comparison '+item.comparison);
    }
  });
  const [x,y]=results.map(r=>r.value);
  const title = x===y ? 'bookEven' : byYear ? (x<y?'bookRise':'bookFall') : 'bookHigher';
  const winner=byYear || x===y ? '' : results[x>y?0:1].label;
  const questions:Record<string,string>={percent:'bookCompare',delta:'bookDelta',gap:'bookGap',ratio:'bookRatio',range:'bookRange'};
  const equations=results.map(r=>r.label+' · '+r.formula+' ≈ '+number(r.value)+(item.comparison==='percent'?'%':''));
  return {question:questions[item.comparison], equations, title, winner};
}
