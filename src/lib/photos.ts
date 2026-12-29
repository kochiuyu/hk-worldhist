import photos from '../data/photos.json';
import { curriculum, topicPath } from './data';
import { studies } from './studies';
import { lessons, pathFor } from './textbook';

export { photos };

export const photoTopics = [
  ...curriculum.topics.map(topic => ({
    id: topic.id, grade: topic.grade, title: topic.name, path: topicPath(topic),
  })),
  ...studies.map(unit => ({
    id: unit.id, grade: unit.grade, title: unit.title, path: 'senior/' + unit.id,
  })),
];

export function photoLesson(photo: typeof photos[number]) {
  const topic = photoTopics.find(t => t.id === photo.unit)!;
  const lesson = lessons.find(item => item.id === photo.id);
  return { title: topic.title, path: lesson ? pathFor(lesson) : topic.path, hash: lesson ? '#case' : '#photos' };
}

export const photoKinds = {
  archive: 'photoArchive',
  later: 'photoLater',
  compare: 'photoCompare',
};
