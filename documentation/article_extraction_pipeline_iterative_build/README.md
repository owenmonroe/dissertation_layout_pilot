# Article Extraction Pipeline — Iterative Build

Turning DocLayout-YOLO boxes and Document AI OCR into articles (title, text,
front/back matter, series, continuations, index terms) with page positions,
plus each issue's imprint. The output is for topic modelling, classification,
juxtaposition analysis and publishing history. Pipeline code:
`pipeline/yolo_output_article_extraction/`; one volume end to end:
`pipeline/run_volume.py`.

## Final version: v8

**v8 (git tag `extraction-v8`, frozen 2026-12-19) is the final pipeline for
this project.** Read **`v8_rules_and_limits.md`** first: it is the master
documentation, with every rule in force, its known limits, the held-out
scores, the OCR evaluation (section 6), and a code map from each rule to the
file, function and thresholds that apply it. The `v*_decisions.md` files are
the history behind it: why each rule was added, with evidence.

- **Output of the final pipeline:** `output/article_extraction/v8/`, one
  folder per volume (CSVs, check images, `run_info.json`) and every volume in
  `output/article_extraction/v8/articles.sqlite` (tables `pages`, `articles`,
  `regions`, `imprints`, `index_check`).
- **Volumes in it:** the 15 build and test volumes, the three v7 held-out
  volumes, the Chambers 1844 build issue (`chambers_1844`) and the v8
  held-out test (`chambers_1844_test`).
- **Held-out score:** v7, three magazines, 56/67 exact (84%); v8, Chambers
  1844, 20/21 exact (95%). Details in `v8_rules_and_limits.md` section 5.
- **OCR evaluation:** text accuracy 0.67% word error (normalised, raw OCR;
  1.10% in the article text); 98.4% of OCR words reach an article, 0.12% are
  in no box. Details in `v8_rules_and_limits.md` section 6; files in
  `evaluation/evaluating_ocr/`.

## Where to read

| File | What it is |
|---|---|
| **`v8_rules_and_limits.md`** | **start here: the master sheet for the final pipeline (v8):** every rule in force, its known limits, held-out scores, the OCR evaluation (accuracy and coverage, section 6), and a code map from each rule to its file, function and thresholds |
| **`rule_origins.md`** | **the pages and articles behind each rule (v2–v8):** the specific article, page or printed element that prompted each rule during gold-list testing. Also a place to see the different forms articles take (epigraphs, sign-offs, stacked headings, untitled fillers, supplements…), with a table grouping the cases by form |
| **`v2_pipeline.md`** | **the v2 pipeline, in full**: volumes, running, every extraction step and rule, output tables and columns, versions, known limits |
| `gold_article_list_annotation_guide.md` | the gold article list of the held-out test volumes (`evaluation/evaluating_v2_article_extraction/gold_article_list_test.csv`, done) and how it is scored: `evaluation/evaluating_v2_article_extraction/evaluate_v2_with_gold.ipynb` → `evaluation/evaluating_v2_article_extraction/` |
| **`v1_to_v2_process.md`** | **how v2 was made**, step by step: v1 checked box by box, v2 rules decided and built, v2 re-checked, front end and freeze; every file used |
| `v1_rules.md` | v1's rules as evaluated (snapshot) |
| `v1_evaluation.md` | the v1 evaluation: method, conventions, results, findings |
| `v2_decisions.md` | decisions 0–10 with evidence and build status |
| `v2_recheck.md` | v2 re-checked against the v1 log (script numbers) |
| `v3_decisions.md` | the v3 decisions, built 2026-11-02, with evidence, status, v2-vs-v3 results and the held-out test (frozen as `extraction-v3`) |
| `v4_decisions.md` | the v4 rules, built 2026-11-03 to 11-06, with evidence, status and v3-vs-v4 results on the seen volumes (frozen as `extraction-v4`, with the held-out test) |
| `v5_decisions.md` | the v5 fixes A–H, built 2026-11-06, with evidence and results on the seen volumes (frozen as `extraction-v5`, with the held-out test) |
| `v6_decisions.md` | the v6 fixes to issue starts, issue numbers and the masthead record, built 2026-11-10 (frozen as `extraction-v6`) |
| `v7_decisions.md` | the v7 masthead, date and SUPPLEMENT fixes from the 84-page masthead check, built 2026-12-02 to 12-09 (frozen as `extraction-v7`) |
| `v8_decisions.md` | v8: Chambers's new series (1844), two columns and 16-page issues; two rules from one build issue, built 2026-12-19 (frozen as `extraction-v8`) |

**Before this:** choosing and checking the layout and OCR models (Document AI,
DocLayout-YOLO, LayoutParser), the box study that chose DocLayout-YOLO, and the
original pilot plan are in `../establishing_layout_detection_AIs/`, e.g.
`../establishing_layout_detection_AIs/evaluation_error_log_documentation.md`.

## Versions

Each rules version has its own code tag, output folder and evaluation log, so
it's always clear which rules produced which output.

| Version | Git tag | Output folder | Evaluation | State |
|---|---|---|---|---|
| v1 | `extraction-v1` | `output/article_extraction/v1/` | `evaluation/evaluating_v1_article_extraction/reading_order_error_log.csv` | Frozen. 74 development pages: 1,068 boxes, 90.9% correct. |
| v2 | `extraction-v2` | `output/article_extraction/v2/` | re-check: `evaluation/evaluating_v1_article_extraction/reading_order_v1_vs_v2.csv`; test volumes: `evaluation/evaluating_v2_article_extraction/gold_article_list_test.csv`, `v2_gold_comp_eval_summary.md` | Frozen 2026-10-16. Held-out test: 72% exact (63/87 on the corrected gold list). Development re-check: of 97 v1 errors, 29 fixed (script-checked), 58 changed, 10 unchanged; no v1-correct box broken. |
| v3 | `extraction-v3` | `output/article_extraction/v3/` | `evaluation/evaluating_v3_article_extraction/gold_article_list_test_v3.csv`, `v3_gold_comp_eval_summary.md` | Frozen 2026-11-02. Held-out test: 62/76 exact (82%). |
| v4 | `extraction-v4` | `output/article_extraction/v4/` | development: v2 and v3 gold lists; held-out: `evaluation/evaluating_v4_article_extraction/gold_article_list_test_v4.csv`, `v4_gold_comp_eval_summary.md` | Frozen 2026-11-06. Held-out test: 95/118 exact (81%). |
| v5 | `extraction-v5` | `output/article_extraction/v5/` | development: v2, v3 and v4 gold lists; held-out: `evaluation/evaluating_v5_article_extraction/gold_article_list_test_v5.csv`, `v5_gold_comp_eval_summary.md`, `evaluate_v5_with_gold.ipynb` | Frozen 2026-11-10. Held-out test: 68/87 exact (78%). |
| v6 | `extraction-v6` | `output/article_extraction/v6/` | development: v2–v5 gold lists | Frozen 2026-11-11. Issue starts and mastheads only. No held-out test. |
| v7 | `extraction-v7` | `output/article_extraction/v7/` | development: v2–v5 gold lists, `build_texts/v7_masthead_check/`; held-out: `evaluation/evaluating_v7_article_extraction/gold_article_list_test_v7.csv`, `v7_gold_comp_eval_summary.md`, `evaluate_v7_with_gold.ipynb` | Frozen 2026-12-09. Mastheads, dates and SUPPLEMENT only; articles identical to v6. Held-out test: 56/67 exact (84%). |
| v8 | `extraction-v8` | `output/article_extraction/v8/` | development: `build_texts/v8_chambers_1844/` (one issue, build gold, page-by-page log); held-out: `evaluation/evaluating_v8_article_extraction/gold_article_list_test_v8.csv`, `v8_gold_comp_eval_summary.md`, `evaluate_v8_with_gold.ipynb` | Frozen 2026-12-19. Chambers 1844 (`chambers_ns`): masthead marks in unboxed lines, 16-page issues, genre labels as front matter; other volumes identical to v7 except one fixed title (Chambers 1836). Held-out test (Chambers 1844, two issues): 20/21 exact (95%). |

How versions are kept apart:
- **Code:** `PIPELINE_VERSION` in `run_extraction.py` decides the output folder.
  Frozen versions (`FROZEN_VERSIONS`) refuse to be written to.
- **Output:** each volume folder has a `run_info.json` with the version, git
  commit, whether the code had uncommitted changes, run date, volume, split
  and pages. Every table has `pipeline_version`, `volume` and `magazine`.
- **Evaluation logs:** each log belongs to one version's output and is never
  overwritten. `make_reading_order_template.py --version <v> --volumes … --out
  <new file>` builds a new one.

To re-run v1 exactly: `git checkout extraction-v1`, run the pipeline, then
`git checkout main`. v1's code writes to the old unversioned folder, so move
or compare its output by hand.

## Status (2026-12-22)

- **Done:**
  - v1–v8 built, frozen and tested; **v8 is the final pipeline**;
  - the OCR evaluation: accuracy (0.67% word error) and coverage (98.4% of
    OCR words reach an article); `v8_rules_and_limits.md` section 6.
- **Next:** the full run of frozen v8 on every volume, 1832–1844. The plan
  and its open questions are in `all_volumes_plan.md` (repo root).

## How the pipeline was built

**v1 → v2.** Every box of v1's output on the 74 build pages was checked by
hand for reading order and article (90.9% correct). The 97 errors became the
10 decisions behind v2 (`v1_to_v2_process.md`, `v2_decisions.md`).

**v3 → v8: goals, rules, held-out test, repeat.** From v2 on, each version
went through the same cycle:
1. **Goals.** The last held-out test's misses were read item by item. Owen
   chose which error types to fix and settled any output conventions before
   a rule was written. A miss only one page shows stays a known limit.
2. **Rules, one at a time.** Each rule follows a printing convention, not a
   particular page. It was built on texts already seen (the 1832 build texts
   and every earlier test volume) and checked on all of them before the next
   rule, so nothing already right changed. The checks: the five hand-verified
   1832 pages (`check_verified.py`), the v1 reading-order log, and every
   earlier gold list.
3. **Freeze.** A git tag, the version added to `FROZEN_VERSIONS`, and all
   volumes rerun into the version's own output folder.
4. **Held-out test, scored once.** Owen annotated a gold article list for new
   issues by hand from the printed pages, before the output was opened
   (`gold_article_list_annotation_guide.md`). `score_gold.py` scored the
   frozen output against it. Those texts then joined the seen texts.
5. **Its misses became the next version's goals.**

Two versions also had a hand check of their own: Owen's 84-page masthead
check for v7 (`build_texts/v7_masthead_check/`), and a page-by-page log of
the Chambers 1844 build issue for v8 (`build_texts/v8_chambers_1844/`).

| Version | Goals (from the previous test) | Held-out exact items |
|---|---|---|
| v2 | the 10 decisions from the v1 box check | 72% |
| v3 | printed rules, mastheads, captions as titles, content set aside as furniture, front matter, sign-offs, footnotes, series | 62/76 (82%) |
| v4 | mastheads and dates, supplements, numbered headings, footnotes, sign-offs and sources | 95/118 (81%) |
| v5 | fixes A–H: headings and OCR noise at a box's end, mastheads, captions, numbered sections, sources, Roman issue numbers | 68/87 (78%) |
| v6 | issue starts, issue numbers, the masthead record | no test (metadata only) |
| v7 | mastheads, dates and SUPPLEMENT | 56/67 (84%) |
| v8 | Chambers's new series (1844): two columns, 16-page issues | 20/21 (95%) |

Each version's goals, rules, evidence and test are in its
`v*_decisions.md`. The rules in force are in `v8_rules_and_limits.md`.

**Early roadmap (agreed 2026-10-16), all done:** documentation and the
`extraction-v1` tag; v2 built and re-checked against the v1 log; the front
end for new volumes (`pipeline/run_volume.py`); v2 frozen and tested against
the first gold list; and the OCR evaluation, done after v8. Of the later
items, the volume index is now used as a series source
(`volume_index.extend_series`). Still open: the full run, illustration
descriptions, and adding checked pages to `verified_pages.json`.

## Running

```
python pipeline/run_volume.py --volume penny_1836                                 # a volume, all steps
python pipeline/yolo_output_article_extraction/run_extraction.py --volume penny   # extraction only
python pipeline/yolo_output_article_extraction/check_verified.py                 # regression check
```

See `v2_pipeline.md` §3 for environments, and `v8_rules_and_limits.md`
section 1 for the final pipeline's output.
