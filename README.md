# hk-worldhist

Trilingual World History for Hong Kong schools. The twelve junior lessons follow the EDB 2019 *History Curriculum Guide (Secondary 1–3)*. The S4–S6 course covers the introduction and both themes in the senior History Curriculum and Assessment Guide.

Live site: [https://kochiuyu.github.io/hk-worldhist/](https://kochiuyu.github.io/hk-worldhist/)

- English (default): `/hk-worldhist/`
- Traditional Chinese (Hong Kong): `/hk-worldhist/zh-hk/`
- Simplified Chinese: `/hk-worldhist/zh-cn/`

## Scope of this version

- [History in photographs](https://kochiuyu.github.io/hk-worldhist/photos/) includes 160 photographs, five per chapter across S1–S6. Search in any of the three languages, filter by grade, topic and type, or compare two photographs side by side. Four guided comparisons include the two Hong Kong airports and Berlin border crossings. The gallery URL preserves filters and the open image or pair.
- [20 S4–S6 chapters](https://kochiuyu.github.io/hk-worldhist/senior/) with 103 dated core sections, 60 further arguments, 60 sections of investigation context and illustrated timelines. The [study index](https://kochiuyu.github.io/hk-worldhist/senior/#study-index) searches questions, case titles and reference labels across all three languages.
- 100 senior studies with 200 credited illustrations, 200 extended readings and 100 case studies per language, 100 statistical tables, indexed charts and locator maps. The 100 locator maps use 62 distinct map backgrounds. There are also 60 chapter illustrations and 40 earlier chapter maps. The [chapter atlas](https://kochiuyu.github.io/hk-worldhist/senior/civic/#atlas) adds 20 interactive maps, 60 place explanations and 40 annotated photographs, prints, maps and figures.
- [50 standalone data-based papers](https://kochiuyu.github.io/hk-worldhist/dbq/) include 12 junior and 38 senior papers. The [12 photo and map challenges](https://kochiuyu.github.io/hk-worldhist/dbq/#visual) include four per senior grade. Each pairs a credited photograph with a new teaching map and a document summary or data table. Ten other [source challenges](https://kochiuyu.github.io/hk-worldhist/dbq/civic-evidence/) combine an image, a map and a referenced document summary. The senior course also includes 20 chapter investigations and 100 exercises pairing data, visual interpretation and historical argument. All 158 senior exercises offer three parts with worked responses and self-assessment. Some are enrichment activities outside Paper 1 scope.
- [178 essay questions](https://kochiuyu.github.io/hk-worldhist/essays/) include 35 in sets A–E, [83 guided essays](https://kochiuyu.github.io/hk-worldhist/essays/#s) and [60 paragraph exercises](https://kochiuyu.github.io/hk-worldhist/essays/#p). [Set D](https://kochiuyu.github.io/hk-worldhist/essays/#d) and [Set E](https://kochiuyu.github.io/hk-worldhist/essays/#e) each have seven full-length models. The guided models combine original framing and conclusions with evidence paragraphs drawn from the lessons. The ten [case-based guides](https://kochiuyu.github.io/hk-worldhist/essays/s74/) link back to their individual cases. Sets A–C have concise answers. Paragraph exercises show one developed argument for students to extend. Each question has a 20-mark self-assessment scheme.
- Six year guides, a shared chapter directory, search and last-reading link. The [timeline](https://kochiuyu.github.io/hk-worldhist/timeline/) combines 320 junior events and 200 dated entries from senior studies. The [revision hub](https://kochiuyu.github.io/hk-worldhist/revision/) brings together quizzes, source papers and investigations.
- Complete S1 Topics 1–4, S2 Topics 5–8 and S3 Topics 9–12 notes, Natural Earth study maps, picture studies, comparison tables, diagrams, glossary, figures and quizzes
- [Study library](https://kochiuyu.github.io/hk-worldhist/library/) with filters for grade, topic, resource type and keyword. Filter settings travel with the URL.
- 80 junior diagrams including chronological sequences, 157 historical profiles, 320 timeline entries and 408 topic glossary entries
- [14 junior written investigations](https://kochiuyu.github.io/hk-worldhist/library/?kind=inquiry) with suggested answers and marking guidance, plus 348 authored quiz questions and 1,112 revision questions derived from the lesson records

Each junior topic has a self-check and a ten-question [event ordering exercise](https://kochiuyu.github.io/hk-worldhist/revision/order-human-needs/). The event groups in `src/lib/sequences.mjs` use timeline IDs in chronological order. The site varies their display order and shows the dated answer after marking.

## Finding chapters across years

Each language has year pages at `s1/` through `s6/`. Open **All chapters** on the homepage for the full directory, or press `/` to search chapters, studies, people and source papers. The year pages link related chapters in both directions. For example, [the S3 Cold War topic](https://kochiuyu.github.io/hk-worldhist/s3/#cold-war) leads to [the S6 study of crisis diplomacy](https://kochiuyu.github.io/hk-worldhist/senior/cuba/). The S4–S6 order is a suggested sequence. Existing links under `senior/` still work.

`src/lib/course.ts` combines the two curriculum lists in reading order. Edit `furtherReading` there to change the additional cross-year links. The comparisons in junior source papers are included automatically. The harbour and year illustrations in `public/harbour.webp` and `public/years.webp` are AI-generated decorations. Historical sources are credited separately.

## Senior scope and assessment

The [course index](https://kochiuyu.github.io/hk-worldhist/senior/) links each syllabus section to its chapters. The guide covers the introduction and Themes A and B on pp. 8–14. The [HKEAA assessment frameworks](https://www.hkeaa.edu.hk/en/hkdse/assessment/assessment_framework/) for 2026–2029 specify two hours for compulsory data-based questions (60%) and 90 minutes for two essays chosen from seven (40%). Check the framework again when adding exam years.

| Guide | Chapters |
| --- | --- |
| Introduction | Making of the modern world |
| A (1) | Hong Kong institutions, international city |
| A (2) | Late Qing through 1949, Mao era, reform and opening |
| A (3)(i) | Japan before and during the war, recovery and regional relations |
| A (3)(ii) | Decolonisation and ASEAN |
| B (4)(i) | Pre-war rivalries and the July Crisis |
| B (4)(ii) | Interwar diplomacy, world wars and peace settlements |
| B (4)(iii)a | Cold War through 1991 |
| B (4)(iii)b | Arab–Israeli conflict, Balkans, South Africa, UN peacemaking |
| B (5)(i) | European reconstruction and integration |
| B (5)(ii) | Population, food, environment, medicine, science and technology |

A (3)(ii) and B (4)(iii)b are examined only in Paper 2. The standalone senior source papers include 14 on Paper 1 topics and two supplementary exercises on ASEAN and UN peacekeeping. The introductory chapter, the Paper 2-only topics and additional comparative examples also have classroom source work. Mark allocations, model answers and study sequence are editorial choices.

## Senior readings and evidence

Each study opens with two dated accounts and their illustrations. Use **Test an interpretation** to consider an alternative explanation before revealing the worked reasoning. The longer readings and a two-paragraph [case study](https://kochiuyu.github.io/hk-worldhist/senior/growth/2/#case) follow the comparison. In the exercise, **Review sources** brings up the relevant material while the student stays on the page. The first two parts carry 3 and 4 marks. The final 8 marks cover the use of each account, their relationship and a supported judgement. Use the exercise print buttons to separate a blank paper, a marking key and a student response. Leaving the page can discard work.

The 200 original background readings contain about 17,200 English words in addition to approximately 28,000 English words in the core sections, dated notes, study judgements, investigation context, interpretation exercises and further arguments. These estimates exclude captions, questions and repeated use in essay answers. The readings cover the same evidence in English, Hong Kong Traditional Chinese and Simplified Chinese.

- A historical explanation connects developments, offers an interpretation and identifies limits to the evidence. The readings are secondary accounts. For example, the [Washington Naval Treaty](https://kochiuyu.github.io/hk-worldhist/senior/japan/3/#readings) comparison explains the 5:5:3 ratio for replacement capital ship tonnage. The linked treaty lets students check Article IV for themselves.
- The background readings have 47 links to documents and institutional histories. The cases add 50 links, including two documents also used in the readings. The cases contain about 11,300 English words, excluding headings, references and repeated use in guided answers. The separate **Further reading** links lead to background articles, with Wikipedia revisions pinned and an English WHO account for smallpox. The linked publications have their own authors and reuse terms. Earlier versions of this site included adapted extracts with credits and licences in those releases.
- Each illustration has its own credit and reuse terms. Captions distinguish later views, memorials, representations and contemporary material. Compare the dates before using images as evidence.
- [Population](https://ourworldindata.org/grapher/population), [GDP per capita](https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database) and [life expectancy](https://ourworldindata.org/grapher/life-expectancy) come from Our World in Data and the datasets credited on each page. Early values are reconstructed. Locations use approximate modern geography, with coastlines from Natural Earth. Each chart sets the first observation for each place to 100. Observations are selected and may be unevenly spaced.
- These are independent teaching materials. The suggested year groups, question formats, timing and marking schemes are editorial choices. The course has no HKEAA endorsement.

## Editing the textbook

Edit the JSON files in `src/data/s1`, `src/data/s2` and `src/data/s3`. Older Python seed scripts predate the expansion and can overwrite it. Preserve IDs for saved revision progress and existing lesson links. Keep the English, Hong Kong Traditional Chinese and Simplified Chinese fields together. The Simplified Chinese draft used OpenCC and received a separate terminology pass. Keep names consistent across the chronology, explanation, caption and model answer. Use the EDB glossary below for Hong Kong terms and preserve the wording of attributed quotations. A subject teacher should review classroom suitability and interpretations.

Edit `src/data/textbook.json` for dated notes, illustrations, statistical exercises and image questions. Each file in `src/data/book/{study-id}.json` contains two readings in timeline order. Match `topic` to the corresponding English title and keep each paragraph’s three languages together. Use `document` for a specific source with a translated label and `further` for optional background reading. Keep the five stable study IDs per chapter. `src/data/synthesis.json` links the guided essays to their evidence, so changing notes also changes worked answers. `src/data/paragraphs.json` contains the additional 60 arguments and references to their companion studies.

Edit `src/data/atlas.json` for the three locations, two annotated images and five cases attached to each chapter. Each map uses a 400 × 310 view box. Keep the labels, captions and case paragraphs together in all three languages. The matching images and Natural Earth map backgrounds are in `public/atlas/`. Guided essays with `cases: true` draw their evidence from the cases linked by their study IDs.

The chapter exercises in `src/data/investigations.json` use the chapter ID and media IDs prefixed with `case-`. Each document links to its source and distinguishes extracts from summaries. The maps use present-day Natural Earth coastlines. The captions explain the historical comparisons, markers and schematic connections. Classroom source work on introductory, essay-only or extension topics is additional practice. The separate source challenges are confined to topics assessed on both papers.

Edit `src/data/essays.json` for essays. Each ID identifies its set and number. The units array links to the chapters needed for preparation. Added photographs and map layers are in `src/data/senior-pictures.json` and `src/data/senior-maps.json`. They share the existing credit and SVG components. Coordinates correspond to the map bounds in `scripts/generate-maps.py`.

Edit `src/data/dbq.json` for written practice and `src/data/senior.json` for senior readings. A junior paper uses its chapter ID and links to a senior reading through `further` and a localised comparison prompt in `bridge`. The first senior paper shares its reading’s ID. Challenges use `unit` to link to a chapter. The `-evidence` papers draw their photographs from the corresponding chapter atlas. A `-visual` paper pairs a dedicated photograph and map (both identified by `visual-<unit>` in the senior media files) with a localised `mapNote` and a linked source. Put localised row headings in `table.labels` when the first column is text. Otherwise the first number in each row serves as the row heading. Parts carry 3, 4 and 5 marks for junior practice or 3, 4 and 8 marks for senior practice. Identify translated extracts, summaries and teaching reconstructions clearly and cite the underlying source. A student can print a blank worksheet, a marking key or their own responses. The page totals self-awarded marks. It does not save responses or scores.

Edit `src/data/photos.json` for the gallery. Each guided comparison in `src/data/photo-pairs.json` references two of these IDs. Store each JPEG under `public/photos/`. Each ID combines a chapter ID and a number from 1 to 5. In S4–S6 this matches the ID of the corresponding case study. Include the creator, licence, original record, dimensions, translated title, visual description, observation question and suggested answer. If a higher-resolution JPEG is available, store it in `public/photos/detail/` and set `large` to this path relative to `public/`. Only the viewer requests this copy. Classify the image as an archive photograph, later view or comparison. Check that the caption distinguishes the date of the photograph from the date of the subject.

Each picture has a local copy, a source link, attribution and reuse terms. Where provided, the record date is the source catalogue date. It can be later than the event depicted. The map bases use modern Natural Earth geography. Use the historical documents for contemporary boundary evidence. See [release notes](PROGRESS.md) for coverage and limitations.

## Official sources

- [History Curriculum and Assessment Guide (Secondary 4–6)](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/pshe/10.Hist_C&A_Guide_e(2015.9.25)_edit_r_23%20Oct_r1.pdf)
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


With the preview running, the optional Playwright for Python tests check cross-year navigation, keyboard search, saved reading links, year filters, map label collisions, source papers, essays, print modes and senior pages in Chromium. Install Playwright and its Chromium browser first, or set `CHROMIUM_PATH` to a local executable. Change `SITE_ROOT` if the preview uses another port.

```bash
SITE_ROOT=http://localhost:4321/hk-worldhist/ python scripts/check-course.py
SITE_ROOT=http://localhost:4321/hk-worldhist/ python scripts/check-maps.py
SITE_ROOT=http://localhost:4321/hk-worldhist/ python scripts/check-dbq.py
SITE_ROOT=http://localhost:4321/hk-worldhist/ python scripts/check-book.py
SITE_ROOT=http://localhost:4321/hk-worldhist/ python scripts/check-photos.py
```
