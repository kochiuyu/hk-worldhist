# hk-worldhist

Trilingual Hong Kong Junior Secondary (S1–S3) World History study site, aligned with the EDB 2019 *History Curriculum Guide (Secondary 1–3)*.

Live site: [https://kochiuyu.github.io/hk-worldhist/](https://kochiuyu.github.io/hk-worldhist/)

- English (default): `/hk-worldhist/`
- Traditional Chinese (Hong Kong): `/hk-worldhist/zh-hk/`
- Simplified Chinese: `/hk-worldhist/zh-cn/`

## Scope of this version

- Full site shell: home, S1–S3 guides, timeline, figures, glossary, revision hub
- Complete S1 Topics 1–4 and S2 Topics 5–8 notes, Natural Earth study maps, picture studies, comparison tables, diagrams, glossary, figures and quizzes
- S3 Topics 9–12 listed with official titles, periods and enquiry questions, marked **Coming soon**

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
