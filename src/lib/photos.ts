import photos from '../data/photos.json';
import { chapters } from './course';
import { lessons, pathFor } from './textbook';

export { photos };

export const photoTopics = chapters;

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
