# Documentation — Master Overview

**Project:** turning scanned nineteenth-century magazines into structured
**articles** for a dissertation. The magazines are the *Penny Magazine*, the
*Saturday Magazine* and *Chambers's Edinburgh Journal*, 1832–1844, from
HathiTrust scans. Each article gets:
- its title and text;
- its sources, bylines and notes (front and back matter);
- series and continuation links;
- index terms;
- its exact place on the page.

Each issue's imprint is kept as well. The articles feed topic modelling,
classification, juxtaposition analysis (what was printed next to what) and
publishing history.

## Overall points

- **Models find, rules decide.** Off-the-shelf AI models draw the layout boxes
  (DocLayout-YOLO) and read the words (Google Document AI). A rule-based
  pipeline written for this project decides everything after that: what is
  a title, where an article starts and ends, what is a source line, what
  belongs to a series.
- **Rules follow printing conventions,** not particular pages (a dash after a
  run-in head, centred rules between items, "To be continued"). That keeps
  them working on volumes they weren't written from. Some misses are
  accepted rather than adding brittle fixes.
- **Build texts and test texts are kept apart.**
  - Rules are developed on *build texts*: at first the 1832 issues (the first
    three of each magazine), later also the volumes earlier versions were
    tested on.
  - Each pipeline version is then frozen and measured on held-out *test
    texts* from later volumes. These are annotated by hand from the printed
    pages, without seeing the output.
- **Every number comes from a script.** Evaluation results are computed and
  saved by scripts and notebooks, never judged by eye.
- **Versions are tagged and frozen.** Each pipeline version has a git tag, its
  own output folder and its own evaluation, and frozen output is never
  overwritten.

## The stages

### 1. Comparing layout AIs (done)

**Models compared on the build texts:**
- **Google Document AI** (Document OCR: layout and text);
- **LayoutParser / PrimaLayout**, a model trained on historical European
  documents. Newspaper Navigator and PubLayNet were tried first and dropped;
- **DocLayout-YOLO**, zero-shot.

**How:** every box each model drew on 9 pages (3 per magazine) was judged by
hand in a box-level error log (merge, split, under-coverage, misplacement,
missed region, mislabel), and compared with hand-drawn gold boxes.

**Findings:**
- On content boxes, YOLO was correct most often: 35.6%, against Document AI
  30.9% and PrimaLayout 18.8%.
- All three split article columns at paragraph level.
- **YOLO** tracks the page well and almost never misses text; its errors are
  mostly splits, which rules can repair.
- **PrimaLayout** misses regions, so text is lost.
- **Document AI** draws boxes across columns.

**Decision:** DocLayout-YOLO for layout, plus Document AI's OCR for the words.

Docs: `establishing_layout_detection_AIs/`.

### 2. Article extraction v1: Document AI + YOLO + rules (done)

- **Built:** the first rule-based pipeline (YOLO boxes + Document AI words →
  articles), tagged `extraction-v1`.

- **Evaluated** box by box on all 74 build pages for reading order and
  article assignment: 1,068 boxes, **90.9% correct**, no reading-order
  errors.
- **The 97 errors became 10 decisions for v2.** Mostly they were front/back
  matter in the wrong place, fillers merged into the item before them,
  series headings joined to titles, and tilt fragments.

Docs: `article_extraction_pipeline_iterative_build/` (`v1_rules.md`,
`v1_evaluation.md`, `v2_decisions.md`).

### 3. Article extraction v2: Document AI + YOLO + rule scripts (done)

**Built:** the 10 decisions, as new rule scripts:
- front and back matter;
- series and continuations;
- printed-rule detection;
- the volume index check;
- duplicate scan pages;
- text recovery;
- tables;
- imprints.

**Re-checked** against the v1 log: of 97 errors, 29 fixed (script-checked),
58 changed and 10 unchanged, with no correct box broken.

**Front end and freeze:** a one-command front end for new volumes
(`pipeline/run_volume.py`), then the code was frozen as `extraction-v2`.

**Tested on held-out issues** from Penny 1836, Saturday 1840 and Chambers 1840
(three issues each), scored against Owen's gold article list of 94 items:
- **72%** of items extracted exactly;
- boundary recall **93%** (v2 rarely misses where an article starts);
- boundary precision **64%** (it over-splits);
- titles 81%;
- all imprints captured.

**Main lessons for v3:**
- The Chambers 1840 masthead isn't recognised, so it splits articles and
  loses issue numbers and dates.
- Illustration captions are taken as titles.
- Untitled poems are set aside as page furniture.

Docs: `article_extraction_pipeline_iterative_build/` (`v2_pipeline.md`,
`v1_to_v2_process.md`, `gold_article_list_annotation_guide.md`).

### 4. Article extraction v3–v8: iterative build and testing (done; v8 is final)

From v3 on, each version followed the same cycle:
1. **Set the goals** from the last test: the error types worth fixing, chosen
   with Owen, with conventions agreed before any rule is written.
2. **Build the rules** on texts already seen (build texts and earlier test
   volumes). Each rule follows a printing convention and is checked so that
   it changes nothing that was already right.
3. **Freeze the version** (git tag, its own output folder).
4. **Test it once on new held-out issues.** Owen annotated a gold article
   list for them by hand from the printed pages, before seeing the output.
   The version was scored against that list by script.
5. **The misses become the next version's goals.**

| Version | Goals | Held-out test | Exact items |
|---|---|---|---|
| v3 | from the v2 test: printed rules, mastheads and issue numbers, captions as titles, content set aside as furniture, front matter, sign-offs, footnotes, series | Penny 1838, Saturday 1834, Chambers 1843 | 62/76 (82%) |
| v4 | from the v3 test: mastheads and dates, supplements, numbered headings, footnotes, sign-offs and sources | Penny 1843, Saturday 1843, Chambers 1837 | 95/118 (81%) |
| v5 | fixes A–H from the v4 test: headings and OCR noise at a box's end, mastheads, captions, numbered sections, sources, Roman issue numbers | Penny 1844, Saturday 1837, Chambers 1840 | 68/87 (78%) |
| v6 | from the v5 test: issue starts, issue numbers, the masthead record | none (issue metadata only) | – |
| v7 | mastheads, dates and SUPPLEMENT, from Owen's 84-page masthead check | Penny 1835, Saturday 1838, Chambers 1836 | 56/67 (84%) |
| v8 | Chambers's new series (1844): two columns, 16-page issues | Chambers 1844, two issues | 20/21 (95%) |

- **v8 is the final pipeline** (frozen 2026-12-19, tag `extraction-v8`).
- **Each test used new texts,** so the scores compare only roughly. The
  latest three-magazine score is v7's (84% exact, boundary recall 99%,
  issue dates 100%).
- **The remaining misses** are mostly splits at headings inside articles and
  front or back matter left in the text. No text is lost in either case.

Docs: `article_extraction_pipeline_iterative_build/v8_rules_and_limits.md`
(the master sheet: every rule in force, limits, scores, code map) and
`v3_decisions.md`–`v8_decisions.md` (why each rule was added, with evidence).

### 5. OCR evaluation (done, December 2026)

- **Part A, accuracy:** Owen transcribed 40 sampled text boxes blind. Document
  AI's word error rate against them is **0.67%** (normalised); in the article
  text it is 1.10%.
- **Part B, coverage:** an automatic count over all 20 v8 volumes of where
  every OCR word ends up. **98.4%** reach an article and 0.12% are in no box,
  mostly from tilted or blurred scans.

Docs: `article_extraction_pipeline_iterative_build/v8_rules_and_limits.md`
section 6; files in `evaluation/evaluating_ocr/`.

### Topic modelling pilot (done on v6 output)

- **Models:** LDA on whole articles and BERTopic on text boxes, both run on
  the frozen v6 output. BERTopic was much better.
- **Final pilot run:** 16 topics, with a small public site in `docs/`.
- **Status:** this is a pilot. The study's topic model will be run on the
  full-run output.

Docs: `topic_modelling/topic_modelling_decisions.md`; code in
`pipeline/topic_modelling/`.

## To do

1. **Full run:** apply frozen v8 to every volume of the three magazines,
   1832–1844. The plan, its open questions and notes are in
   `all_volumes_plan.md` (repo root).
2. **Checks on the full run:** the OCR coverage count (Part B) on every
   volume, the regression check (`check_verified.py`), and the printed-index
   check.
3. **Topic modelling on the full corpus:** a new topic-count sweep, topic
   labels, and the co-occurrence and juxtaposition analysis.

## Folder architecture

```
dissertation_layout_pilot/
├── all_volumes_plan.md               the plan for the full run on all volumes
├── build_texts/                      1832 build PDFs (rules developed on these), v7 masthead check, v8 Chambers 1844 build issue
├── docs/                             the public topic-modelling site (GitHub Pages)
├── documentation/
│   ├── documentation_README.md       this page
│   ├── establishing_layout_detection_AIs/          stage 1: the models, their setup, the box evaluation
│   ├── article_extraction_pipeline_iterative_build/ stages 2–5: the article pipeline v1–v8 and the OCR evaluation
│   └── topic_modelling/                            the topic modelling pilot: decisions and results
├── evaluation/
│   ├── evaluating_layout_detection/      stage 1: box error log, analysis notebook, gold boxes, eval images
│   ├── evaluating_v1_article_extraction/  stage 2: reading-order error log, v1-vs-v2 comparison
│   ├── evaluating_v2_article_extraction/  stage 3: gold article list, scoring script (score_gold.py) + notebook, results
│   ├── evaluating_v3…v8_article_extraction/ stage 4: each version's held-out test: Owen's gold list, test PDFs, scores
│   ├── evaluating_ocr/                   stage 5: OCR accuracy (Part A) and coverage (Part B)
│   └── topic_modelling/                  topic count sweeps and explorer notebooks
├── output/
│   ├── output_images_json_establishing_layout_AIs/  model output on the build texts (Document AI, YOLO, PrimaLayout)
│   ├── output_images_json_v*_…/                     model output (Document AI, YOLO) on each version's test texts
│   ├── article_extraction/<version>/<volume>/       extracted articles: CSVs, SQLite, check images, figures (v8 = final)
│   └── topic_models/                                topic model runs
├── pipeline/
│   ├── run_volume.py, run_doclayoutyolo_batch.py, run_docai_batch.py, run_prima_batch.py, …
│   ├── yolo_output_article_extraction/   the rule-based article pipeline (config, layout, text, articles, series, …)
│   └── topic_modelling/                  LDA and BERTopic code
├── venv_build_test/                  environment setup checks and pdf_to_images.py (environments themselves git-ignored)
├── models/                           downloaded model weights (git-ignored)
└── work_diary/diary.md               dated working log
```

## Other documentation pages

**Stage 1, `establishing_layout_detection_AIs/`**

| Page | What it covers |
|---|---|
| `pilot_steps.md` | the original pilot plan |
| `docai_model_documentation.md` | Document AI: processor, setup, cost, runs, limitations |
| `doclayoutyolo_model_documentation.md` | DocLayout-YOLO: model, settings, setup, runs |
| `layoutparser_model_documentation.md` | LayoutParser / PrimaLayout: model, settings, the models dropped |
| `box_label_taxonomy.md` | the box labels everything was mapped to |
| `box_index_ordering.md` | what the `#N` box labels on eval images mean |
| `evaluation_error_log_documentation.md` | the box-level error log: method, conventions, eval images |

**Stages 2 onward, `article_extraction_pipeline_iterative_build/`**

| Page | What it covers |
|---|---|
| **`v8_rules_and_limits.md`** | **very important, start here: the master sheet for the final pipeline (v8):** every rule in force, known limits, held-out scores, a code map, **and the OCR evaluation (section 6): text accuracy (0.67% word error) and coverage (98.4% of OCR words reach articles)** |
| `README.md` | the pipeline's guide: versions, status, how it was built, how to run |
| `v2_pipeline.md` | the v2 pipeline in full: every step, rule and output column |
| `v1_to_v2_process.md` | how v2 was made, step by step, with every file used |
| `v1_rules.md` | v1's rules as evaluated (snapshot) |
| `v1_evaluation.md` | the v1 evaluation: method, conventions, results |
| `v2_decisions.md` | the 10 decisions behind v2, with evidence and status |
| `v2_recheck.md` | v2 re-checked against the v1 log |
| `gold_article_list_annotation_guide.md` | how the test texts were annotated, and how they are scored |
| `v3_decisions.md`–`v8_decisions.md` | each version's goals, rules, evidence and held-out test |

**Topic modelling, `topic_modelling/`**

| Page | What it covers |
|---|---|
| `topic_modelling_decisions.md` | the pilot on v6: corpus, LDA vs BERTopic, choosing 16 topics, limits |
