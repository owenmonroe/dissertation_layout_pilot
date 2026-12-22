# Plan: applying the pipeline to all magazine volumes

A working plan for running the article-extraction pipeline over every volume
of the Penny Magazine, the Saturday Magazine and Chambers's Journal. Notes
and suggestions are added here as they come up; none is decided until it
says so.

## Where things stand (2026-12-22)

**Ready for the full run.** The pipeline was built version by version (v1–v8).
Each version had set goals and was frozen, then tested once on new issues
against a gold article list Owen annotated by hand from the printed pages.
**v8 (tag `extraction-v8`, frozen 2026-12-19) is the final pipeline.** The
rules in force, known limits and scores are in
`documentation/article_extraction_pipeline_iterative_build/v8_rules_and_limits.md`.

The steps planned before the full run are done:
1. **v7 written up and frozen** (`v7_decisions.md`, tag `extraction-v7`).
   *Done 2026-12-09.*
2. **Final held-out tests.** v7 on three magazines: 56/67 exact (84%). v8 on
   Chambers 1844: 20/21 exact (95%). *Done 2026-12-19.*
3. **OCR text evaluation.** Word error rate 0.67% (normalised, raw OCR;
   1.10% in the article text). 98.4% of OCR words reach an article, and
   0.12% are in no box, mostly on tilted or blurred scans.
   `v8_rules_and_limits.md` section 6. *Done 2026-12-22.*

## The full run: what to settle (suggestions, not decided)

1. **Output folder.** The full run gets its own name (e.g. `full_run`), not a
   version number (Owen, 2026-12-19; name to decide). The code currently
   writes to `v9`, which is identical to v8. The run should be made from the
   frozen v8 code, with the commit recorded in `run_info.json`.
2. **Volume keys.** Name by volume number and edition, not by year (see the
   note below); decide before the run, so every output and table uses the
   final keys.
3. **The volume list.** Every volume of each magazine, 1832–1844: its source
   scan (HathiTrust ID), pages, and edition. Note duplicate or US-reprint
   volumes (Chambers 1840 is an American reprint).
4. **Model runs.** Page images, DocLayout-YOLO and Document AI for every page
   (`pipeline/run_volume.py`). Estimate the Document AI cost and run time
   from the page count before starting.
5. **Checks on every volume, by script:**
   - the OCR coverage count (`evaluation/evaluating_ocr/ocr_coverage.py`),
     flagging pages where unusually many words fall out;
   - the printed-index check (`volume_index.py`), where a volume has an index;
   - the regression check (`check_verified.py`), to confirm the code is v8;
   - a look at pages the run flags (no masthead found, unread issue numbers,
     repeat scans).
6. **Afterwards:** topic modelling on the full corpus (a new topic-count
   sweep), then the co-occurrence and juxtaposition analysis.

## Notes and suggestions

### Chambers new series (1844): its own stage (decided and done as v8, 2026-12-19)

*Outcome:* built as v8 from one build issue (`build_texts/v8_chambers_1844/`).
It runs as its own magazine entry (`chambers_ns`: two columns, 16-page
issues), so the older volumes' output didn't change. It was tested on two
held-out issues (20/21 exact). Details in `v8_decisions.md`. The original
note follows.

**The problem.** Chambers's Journal starts a new series in 1844
(`chambers_v1.2_1844_osu-…pdf`) with a new look (Owen, 2026-12-09):
- a masthead similar to before;
- two columns, not three;
- a border around the text and clear rule lines, almost like boxes;
- footnotes that run across several pages, not seen before;
- miscellany articles at the end, spaced out, often signed off with a dash.

The rules were built on the old three-column Chambers and have never seen
this layout. It has to be in the final study.

**Suggestion.** Keep it out of the v7 held-out test, which scores the layout
the rules were built for, and give it its own stage after that:
1. a build sample of new-series issues (seen, used to build rules);
2. new rules for what fails there (these became v8), checked so the old
   Chambers volumes don't change;
3. its own held-out test: three fresh new-series issues, gold written first.

**Scope.** 1844 is the last year of the study for all three magazines (Owen,
2026-12-09), so the new series is one volume, `chambers_v1.2_1844`, the
final Chambers volume in the study.

### Volume keys: name by volume number and edition, not by year (suggestion, not decided)

**The problem.** Volume keys are named by the year a volume starts
(`chambers_1839`). Volumes span years, and a magazine can have more than one
edition, so a year-only key is ambiguous. Two different Chambers volumes
already have issues dated 4, 11 and 18 January 1840:

| Pipeline key | Volume | Issues | Issue dates | Test |
|---|---|---|---|---|
| `chambers_1839` | Vol. 8, Edinburgh | Nos. 414–416 | 01-04 / 01-11 / 01-18-1840 | v2 |
| `chambers_1840` | Vol. 9, American reprint | Nos. CV–CVII | 01-04 / 01-11 / 01-18-1840 | v5 |

The v2 gold list names Vol. 8 `chambers_1840` (by its issue dates), so its
scorer has to map the name back (`VOLUME_ALIASES` in
`evaluation/evaluating_v2_article_extraction/score_gold.py`). This has caused
confusion in several sessions, and will get worse across all volumes.

**Suggestion.** From the full run on, a key names the magazine, the volume
number and, where needed, the edition: `chambers_v08`, `chambers_v09_us`,
`penny_v05`, `saturday_v10`. The years a volume covers and its first and last
issue dates go in columns of a volume table, not in the key.

- Frozen v1–v8 outputs keep their current keys.
- One mapping table (old key → new key) is kept for the earlier outputs and
  gold lists, so no scorer needs its own aliases.
- Gold lists use the same keys as the pipeline.

**Open question.** What counts as an edition, and how to tell one from
another within a volume: the full Chambers Vol. 9 is not all US-printed
(Owen, 2026-12-02). Revisit with Owen's reading of the full volume.
