# hk-worldhist

Trilingual Hong Kong Junior Secondary (S1–S3) World History study site, aligned with the EDB 2019 *History Curriculum Guide (Secondary 1–3)*.

Live site: [https://kochiuyu.github.io/hk-worldhist/](https://kochiuyu.github.io/hk-worldhist/)

- English (default): `/hk-worldhist/`
- Traditional Chinese (Hong Kong): `/hk-worldhist/zh-hk/`
- Simplified Chinese: `/hk-worldhist/zh-cn/`

## Scope of this version

- Full site shell: home, S1–S3 guides, timeline, figures, glossary, revision hub
- Complete S1 Topics 1–4, S2 Topics 5–8 and S3 Topics 9–12 notes, Natural Earth study maps, picture studies, comparison tables, diagrams, glossary, figures and quizzes
- [Study library](https://kochiuyu.github.io/hk-worldhist/library/) with filters for grade, topic, resource type and keyword. Filter settings travel with the URL.
- 324 images, 84 schematic study maps, 80 diagrams including chronological sequences, 157 historical profiles, 320 timeline entries and 408 topic glossary entries
- [14 written investigations](https://kochiuyu.github.io/hk-worldhist/library/?kind=inquiry) with suggested answers and marking guidance, plus 348 authored quiz questions and 1,112 revision questions derived from the lesson records

Each topic has a self-check and a ten-question [event ordering exercise](https://kochiuyu.github.io/hk-worldhist/revision/order-human-needs/). The event groups in `src/lib/sequences.mjs` use timeline IDs in chronological order. The site varies their display order and shows the dated answer after marking.

## Editing the textbook

Edit the JSON files in `src/data/s1`, `src/data/s2` and `src/data/s3`. Older Python seed scripts predate the expansion and can overwrite it. Preserve IDs for saved revision progress and existing lesson links. Keep the English, Hong Kong Traditional Chinese and Simplified Chinese fields together. New Simplified Chinese passages used OpenCC conversion and need human editorial review.

Each picture has a local copy, a source link, attribution and reuse terms. Where provided, the record date is the source catalogue date. It can be later than the event depicted. The map bases use modern Natural Earth geography. Use the historical documents for contemporary boundary evidence. See [release notes](PROGRESS.md) for coverage and limitations.

## Official sources

- [History Curriculum Guide (Secondary 1–3) (2019), English](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/pshe/Hist_Curr_Guide_S1-3_Eng_final_10072019.pdf)
- [《歷史科課程指引（中一至中三）》（2019）中文版](https://www.edb.gov.hk/attachment/tc/curriculum-development/kla/pshe/Hist_Curr_Guide_S1-3_Chi_final_10072019.pdf)
- [An English–Chinese Glossary of Terms Commonly Used in the Teaching of History](https://www.edb.gov.hk/attachment/tc/curriculum-development/kla/pshe/references-and-resources/history/History_glossary_clear.pdf)

## Develop

Requires Node 22.

```bash
npm ci
npm run check
npm run build
npm run check:dist
npm run preview
```

`npm run check` validates trilingual data, curriculum metadata, cross-references and quiz integrity, then runs `astro check`. `npm run check:dist` verifies built routes, internal links, document language and landmarks.


With the preview running, the optional Playwright for Python test checks labelled map previews for collisions in Chromium. Install Playwright and its Chromium browser first, or set `CHROMIUM_PATH` to a local executable. Change `SITE_ROOT` if the preview uses another port.

```bash
SITE_ROOT=http://localhost:4321/hk-worldhist/ python scripts/check-maps.py
```
