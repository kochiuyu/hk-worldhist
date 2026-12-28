import { orderQuestions } from './sequences.mjs';

// Stable question keys keep revision history valid as new source records arrive.
function rank(value) {
  let h = 17;
  for (const ch of value) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  return h >>> 0;
}
const locales = ['en', 'zh-HK', 'zh-CN'];
const enZh = (en, hk, cn) => ({ en, 'zh-HK': hk, 'zh-CN': cn });
const combine = (a,b) => enZh(...locales.map(l => a[l] + ' · ' + b[l]));

export function practice(topics, terms, events, pictures) {
  const questions = [];
  /** @type {import('./types').QuizSet[]} */
  const sets = [];
  for (const {id:topicId, grade} of topics) {
    const order = orderQuestions(topicId, grade, events, rank);
    questions.push(...order);
    sets.push({
      id: 'order-' + topicId, kind: 'skill', grade, topicId,
      title: enZh('Put events in order', '事件排序練習', '事件排序练习'),
      questionIds: order.map(question => question.id),
    });
    const groups = [
      ['words', enZh('Concepts in context','辨認概念','辨认概念'),
        terms.filter(t=>t.topicIds[0]===topicId).map(t=>({
          key:t.id, noteAnchor:t.noteAnchor, stem:t.short, choice:t.term, explanation:combine(t.definition,t.example)
        }))],
      ['dates', enZh('Events and dates','大事與年份','大事与年份'),
        events.filter(e=>e.topicId===topicId).map(e=>({
          key:e.id, noteAnchor:e.noteAnchor, stem:combine(enZh('When?', '何時發生？','何时发生？'),e.title),
          choice:e.yearLabel, explanation:e.detail, year:e.year
        }))],
      ['sources', enZh('Interpreting sources','解讀史料','解读史料'),
        pictures.filter(p=>p.topicId===topicId && p.section).map(p=>({
          key:p.id, noteAnchor:p.section, stem:p.studyQuestion, choice:p.studyAnswer,
          explanation:combine(p.title,p.studyAnswer), pictureId:p.id
        }))],
    ];
    for (const [kind,title,items] of groups) {
      const questionIds = [];
      for (const item of items) {
        const id = 'practice-' + kind + '-' + item.key;
        const options = [item.choice];
        const others = items.filter(o=>o!==item && (item.year===undefined || o.year!==item.year))
          .sort((a,b)=>rank(id+a.key)-rank(id+b.key));
        for (const other of others) {
          if (options.length === 4) break;
          if (!options.some(o=>locales.some(l=>o[l]===other.choice[l]))) options.push(other.choice);
        }
        if (options.length < 4) continue;
        const answer = rank(id)%4;
        [options[0],options[answer]] = [options[answer],options[0]];
        const {noteAnchor,stem,explanation,pictureId} = item;
        questions.push({id,topicId,grade,noteAnchor,stem,options,answer,explanation,pictureId});
        questionIds.push(id);
      }
      if (questionIds.length) sets.push({id:kind+'-'+topicId,kind:'skill',grade,topicId,title,questionIds});
    }
  }
  return {questions,sets};
}
