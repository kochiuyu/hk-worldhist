import guided from '../data/synthesis.json';
import { lessons } from './textbook';

const byId = new Map(lessons.map(l=>[l.id,l]));
export const synthesis = guided.map(item=>{
  const evidence = item.refs.map(id=>byId.get(id)!);
  const units = [...new Set(evidence.map(l=>l.unit))];
  return {...item, evidence, units};
});
