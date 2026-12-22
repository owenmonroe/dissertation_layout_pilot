# Article Extraction — v8 Decisions

v8 adds Chambers's Edinburgh Journal, new series (1844), to the pipeline. In
1844 Chambers changes its look: two columns instead of three, a ruled border
around the page, and 16-page issues instead of 8. 1844 is the last year of the
study, so this is the final Chambers volume (`all_volumes_plan.md`).

**What v8 changes:**
- **A new magazine entry, `chambers_ns`,** in `magazine_rules_config.py`: two
  columns, 16-page issues, and the old Chambers wording for the masthead,
  issue number and imprint.
- **Two rules,** each checked so that nothing else in the pipeline changes,
  apart from one intended fix (rule 2).
- **Nothing else:** Penny, Saturday and the old Chambers come out as in v7.

**Status:** built and checked 2026-12-19. Frozen 2026-12-19 as
`extraction-v8`; all nineteen volumes rerun from commit `491f759` with no
uncommitted changes. New work goes into v9.

**Held-out test (2026-12-19):** 20 of 21 gold items exact (95%), on two
Chambers 1844 issues not opened while v8 was built (see "Held-out test"
below). The build-issue scores below are build material: the rules were
written from them.

## Build material

- **One issue:** No. 23, 06-08-1844, pp. 353–368 (PDF pages 7–22, index on
  3–6): `build_texts/v8_chambers_1844/chambers_v1.2_1844_v8_build_1issue.pdf`,
  volume key `chambers_1844`.
- **Build gold:** `gold_article_list_build_v8.csv`, 9 articles and the
  imprint, written by Owen from the printed pages. Corrected during the check
  (Owen): Facts about the Chinese is a continuation ("SECOND ARTICLE."), not a
  series; two titles fixed to the printed wording ("Geographical", "Domestic
  Use").
- **Page-by-page check:** `reading_order_log_v8_baseline.csv`, 192 boxes from
  the v7 baseline run, gone through with Owen box by box. 18 errors, from five
  causes (below). The log's article numbers are the baseline's: they shift by
  one after rule 1 removes the stray masthead article.

## Results

Build issue against the build gold (`score_gold.py`):

| Step | Exact | Precision | Titles | Front matter | Series | Illustrations | Issue no. | Date |
|---|---|---|---|---|---|---|---|---|
| v7 rules (baseline) | 8/9 | 9/11 | 8/9 | 1/4 | 1/3 | 8/9 | 0/9 | 0/9 |
| 1. Masthead marks in unboxed lines; 16-page issues | 8/9 | 9/10 | 8/9 | 1/4 | 1/2 | 9/9 | 9/9 | 9/9 |
| 2. A genre label under a title is front matter | **8/9** | **9/10** | **9/9** | **2/4** | **1/1** | **9/9** | **9/9** | **9/9** |

- **Unchanged throughout:** boundary recall 9/9; back matter in place 10/10
  (all eight footnotes and both source credits); continued-from,
  to-be-continued and editorial notice 9/9; imprint complete.
- **Scores per step:** `build_texts/v8_chambers_1844/baseline_v7_rules/`,
  `rule1_masthead/`, `rule2_genre_label/`.

**Causes found in the page-by-page check** (v7 baseline):

| | Cause | Log errors | v8 |
|---|---|---|---|
| A | Masthead not recognised | 4 | fixed (rule 1) |
| B | Page numbers lost: read on 2 of 16 pages | 1 | left (below) |
| C | Jean de Nivelle split at the song's heading | 9 | left (below) |
| D | Stacked headings "HELP YOURSELF / A TALE" | 2 | fixed (rule 2) |
| E | Epigraph, verse inside a footnote, "May, 1844" dateline | 3 | left (below) |

**No change elsewhere:**
- **The eighteen other volumes:** v8's output tables are identical to v7's
  for seventeen of them (the fifteen volumes and two of the three v7 held-out
  volumes). Chambers 1836 changes in one article, an intended fix (rule 2).
- **Masthead check:** 84/84 starts, 56/57 numbers, 47/65 dates, 83/84
  SUPPLEMENT; the results file is identical to v7's.
- **Verified pages:** 5/5 match (`check_verified.py`).

---

## 1. Masthead marks in unboxed lines; 16-page issues

**Decision.** Two parts, needed together.

- **Masthead marks in unboxed lines.** An issue starts on a page whose top
  carries masthead wording ("No. 23.", "PUBLISHED EVERY SATURDAY", "PRICE ONE
  PENNY"). v7 looked for that wording only inside YOLO's boxes. Chambers
  1844's number line, "No. 23. NEW SERIES.", has no box, and the ribbon title
  is read out of order ("CHAMBERS JOURNAL EDINBURGH"), so nothing marked the
  start. Masthead wording in a Document AI line outside every box, in the top
  band of the page (`ISSUE_MARK_TOP`), now marks the start too. It is the
  same wording v7 trusts inside boxes, so it is not specific to 1844: any
  masthead can lose a line this way. Once the start is found, the existing
  masthead rules take the ribbon, byline, date line and price into the
  masthead.
- **Issue length per magazine.** The issue rhythm (v6) assumed a new issue
  every 8 pages in every magazine. Issue length is now a setting on each
  magazine (`issue_pages`): 8 for Penny, Saturday and the old Chambers, 16
  for every Chambers 1844 issue (Owen). Without it, rule 1's start put a
  false issue start at page 15 (p. 361), splitting "Help Yourself" and
  labelling half the issue No. 24.

**Status:** built and checked. Issue number 0/9 → 9/9, date 0/9 → 9/9. The
stray "Conducted by…" article, the false illustration (the ribbon) and the
false series "Saturday June" (the date line) are gone: precision 9/11 →
9/10, illustrations 8/9 → 9/9, series 1/3 → 1/2. Every other volume
identical to v7.

## 2. A genre label under a title is front matter

**Decision.** Two stacked headings are read as a series leader over a title
("BIOGRAPHIC SKETCHES." / "DR. ADAM.", v2). When the second heading is only a
genre label, the first is the title and the label is front matter: "HELP
YOURSELF." / "A TALE." The label must be the whole heading: "A" or "AN", up
to two words, then a form noun (tale, story, sketch, legend, fable, romance,
narrative, anecdote, allegory, parable, ballad, poem, fragment,
reminiscence). So "A TRUE STORY." and "AN ENGLISH VILLAGE SKETCH." are
labels, but "A TALE OF THE SEA" and "A LEGEND OF THE RHINE" stay titles.
It sits beside v2's "SECOND ARTICLE." and "INTRODUCTION." pattern
(`GENERIC_HEADING`).

**Status:** built and checked. Titles 8/9 → 9/9, front matter 1/4 → 2/4,
series 1/2 → 1/1.

**Elsewhere:** one change, in Chambers 1836 (a v7 held-out volume): "THE
STRANGE FISH" / "AN ENGLISH VILLAGE SKETCH." v7 took the subtitle as the title
and "The Strange Fish" as a series; v8 gives the title "THE STRANGE FISH" with
front matter "AN ENGLISH VILLAGE SKETCH.", as in Owen's v7 gold list (row 18).
The rule fixes a page neither of us looked at while building it. The v7
held-out score stays as recorded.

---

## Held-out test (2026-12-19)

**Setup.**
- **Issues:** Chambers's Edinburgh Journal, new series, Nos. 24 and 25
  (06-15-1844 and 06-22-1844), printed pp. 369–400, PDF pages 7–38, index on
  3–6: `evaluation/evaluating_v8_article_extraction/test_text_extraction_v8/chambers_v1.2_1844_v8_test_2issues.pdf`.
  Neither Owen's gold nor the PDF was opened while v8 was built.
- **Gold:** `gold_article_list_test_v8.csv`, 21 articles and 2 imprints, by
  Owen from the printed pages. Format only changed: Mac Roman converted to
  UTF-8; the empty `gold_id` column numbered 1–23. One correction after the
  run (Owen, 2026-12-22): gold 4's footnote moved from front matter to back
  matter, because footnotes are always back matter (see "What went wrong").
- **Run:** once, with the code of tag `extraction-v8` and only the test volume
  added to `magazine_rules_config.py`. Volume key `chambers_1844_test`
  (`chambers_1844` is the build issue); `score_gold.py` maps the gold's name
  for this gold list only (`VOLUME_ALIASES`, now per gold list; v2, v3 and v5
  results unchanged).
- **Results:** `v8_gold_comp_eval_{items,pipeline_articles,pieces,imprints}.csv`,
  `v8_gold_comp_eval_summary.md`, `evaluate_v8_with_gold.ipynb`.

**Results** (`score_gold.py`):

| | Chambers 1844 (2 issues) |
|---|---|
| Exact | **20/21 (95%)** |
| Merged / split / lost | 0 / 1 / 0 |
| Boundary recall / precision | 21/21 (100%) / 21/22 (95%) |
| Titles | 19/21 |
| Front matter in place | 2/4 |
| Back matter in place | 15/15 (13 footnotes, 2 source credits) |
| Series | 3/4 |
| Continued from / to be continued | 21/21 / 20/21 |
| Illustrations / editorial notice | 21/21 / 21/21 |
| Issue number / date | **21/21 / 21/21** |
| Imprints complete | 2/2 |

Earlier held-out tests (three magazines each, different texts, so only a rough
comparison): v3 82%, v4 81%, v5 78%, v7 84% exact.

**What went wrong.**
- **Gold 21 (Chinese Puffing), the one split, is a scorer artifact:** the
  gold's last words, "in the United Kingdom.'", also occur in the article
  before it (Postage-Labels), and OCR read Chinese Puffing's own ending as
  "Kingdoms.'", so the scorer finds the end in the wrong article. The
  pipeline's article is right. The score is left as the scorer gives it.
- **Gold 8 (The Bridge of Sighs), a poem:** its epigraph ("'Drowned!
  Drowned!'—Hamlet.") is read as text, so the poem, opening with a word in
  capitals ("ONE more unfortunate"), starts a new untitled article. The title
  and epigraph are left as a two-word article (the one extra article); the
  source line "[From Hood's Magazine, May, 1844.]" is missing. Title missing,
  front matter missing.
- **Gold 16, stacked headings:** "RECOLLECTIONS OF AN ITALIAN." over "ARREST
  OF THE ABBÉ BARTHÉLEMY.*" Owen's gold reads the first as the title and the
  second as front matter; the pipeline reads a series leader over a title
  ("candidate: leader in one issue so far"). Title wrong, extra series. Whether
  this is a recurring series will show in the full volume.
- **Gold 4 (Beau Brummell): a gold error, corrected.** The footnote giving
  the book under review has its mark on the title. The gold first put it in
  front matter; the pipeline puts it in back matter, where it is printed.
  Owen (2026-12-22): footnotes are always back matter, so the pipeline was
  right and the gold was corrected. The scores above are from the corrected
  gold; before it, front matter was 2/5 and back matter 14/14.
- **Gold 3 (Facts About the Chinese, third article):** to be continued in the
  gold from Owen's knowledge of the volume; the page prints nothing, so the
  pipeline cannot know.
- **Printed page numbers:** read on 1 of 32 pages, as on the build issue.
  Both issue starts were found by their mastheads and the two issues run
  straight on, so numbers and dates are all right.

## Code

- `magazine_rules_config.py`: `Magazine.issue_pages` (default 8); the
  `chambers_ns` magazine; the `chambers_1844` volume (`v8_build`, model
  output in `output/output_images_json_v8_chambers_1844/`).
- `layout.py`: `mark_masthead(pg, unboxed)`: masthead wording in unboxed
  lines (1).
- `run_extraction.py`: `read_page` passes the unboxed lines to
  `mark_masthead` (1); `issue_rhythm` uses the magazine's `issue_pages` (1).
- `articles.py`: `GENRE_LABEL` (2).

## Left as they are

Owen: splits and front/back-matter misses are errors to live with, since no
text is lost.

- **Jean de Nivelle split (C):** the song's own heading, "JEAN DE NIVELLE.",
  starts a new article under "No. IV. JEAN DE NIVELLE." The song, its
  footnotes and its commentary go to the second article. The same kind of
  split as the v7 held-out section heads.
- **Front and back matter (E):** the epigraph under Jean de Nivelle stays in
  the text; the French verse quoted in a footnote is read as text; London
  Chit-Chat's dateline "May, 1844." stays at the start of its text (minor).
- **Page numbers (B):** read on 2 of 16 pages. On even pages YOLO boxes the
  number as a title, which is set aside but not read; on odd pages it draws
  no box; on p. 354 the number is merged into the text box below (and into
  the article text). The pipeline counts on from the numbers it reads, so all
  16 pages are numbered and the volume index still matches. The risk is a
  full volume with missing or repeated scans, where counting on goes wrong
  without a sign (as with Penny No. 200 in the v7 test). To revisit if the
  held-out test shows issue-number or index errors.

## Next

1. OCR text evaluation.
2. The all-volumes plan (`all_volumes_plan.md`): v8 is expected to be the last
   version before the pipeline is run on the full volumes (Owen).
