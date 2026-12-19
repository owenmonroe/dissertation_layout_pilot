# Article Extraction — v7 Decisions

v7 revises how mastheads, issue numbers, dates and the SUPPLEMENT word are
read. Owen asked for one more masthead check before the final evaluation,
because mastheads had caused many problems in earlier versions. He gathered
84 new single pages from across the three magazines: issue-start mastheads,
supplement mastheads, and inner pages whose running heads carry the date or
the word SUPPLEMENT.

**What v7 changes:**
- **Metadata only:** issue starts, numbers, dates, the SUPPLEMENT word and
  the masthead record.
- **One OCR placement fix:** words on a turned page are placed correctly
  (fix 4).
- **Nothing else:** no rule for article boundaries, titles, front or back
  matter, series or figures changed.

**Status:** built and checked 2026-12-02 to 2026-12-09. Frozen 2026-12-09 as
`extraction-v7`; all fifteen volumes rerun from commit `c18f900` with no
uncommitted changes. New work goes into v8.

**Held-out test (2026-12-19):** 56 of 67 gold items exact (84%), on three
fresh volumes (see "Held-out test" below). The masthead check scores below are
build material: the rules were written from them.

## The masthead check

- **Pages:** `build_texts/v7_masthead_check/masthead_pages.pdf`, 84 pages
  (Chambers 6, Penny 31, Saturday 47). A sorted copy with a label on each page
  is `masthead_pages_sorted.pdf` (not in git: 72.5 MB).
- **Answer key:** `masthead_check_sheet.csv`, every row checked by Owen: issue
  start, issue number, date (MM-DD-YYYY, or MM-YYYY for a monthly supplement),
  and whether SUPPLEMENT is printed in the masthead or running head.
- **Scorer:** `score_mastheads.py [label]` reads each page on its own
  (`run_extraction.read_page`) and writes `masthead_check_results_<label>.csv`.
- **What it does not test:** each page is read alone, so the 8-page rhythm,
  numbers inferred from neighbouring issues, dates taken from other pages of
  the issue and borrowed years are not tested. Owen chose not to test the
  rhythm in this run.

## Results

Masthead check pages, against Owen's sheet:

| Step | Starts | Numbers | Dates exact | SUPPLEMENT |
|---|---|---|---|---|
| v6 | 80/84 | 43/57 | 26/65 | 77/84 |
| 1. Masthead lines inside a picture box count | 80 | 51 | 33 | 81 |
| 2. Dates read along the masthead row | 80 | 51 | 38 | 81 |
| 3. Days the seal adds a digit to | 80 | 51 | 42 | 81 |
| 4. Turned pages | 83 | 54 | 42 | 81 |
| 5. Abbreviated months and ", to" ranges | 83 | 54 | 45 | 81 |
| 6. Masthead boxed as page furniture | 84 | 56 | 46 | 82 |
| 7. Masthead walk stops at the top band | 84 | 56 | 46 | 83 |
| 8. Tilted masthead rows | **84/84** | **56/57** | **47/65** | **83/84** |

- **Dates:** a further 6 are right except for a year the page does not print,
  12 are missed, and none is wrong. There are no false starts on inner pages
  at any step.
- **The fifteen volumes:** article output is identical to v6. The only
  changes are intended:
  - Penny 1836 and 1838: masthead text gains the issue number. Penny 1838
    Nos. 431 and 432 are now read, not inferred from neighbours.
  - Saturday 1840 p6 (a turned page): its words are placed correctly. The
    masthead record, unboxed text and box texts change. The issue is still
    No. 482, 01-04-1840.
- **Verified pages:** 5/5 match (`check_verified.py`).
- **The v2–v5 gold lists (seen, not held-out):** 36 issues in 12 volumes. Issue
  numbers 36/36 and issue dates 36/36. That includes two monthly supplements
  (MM-YYYY) and two Penny supplement ranges, dated by their end date. The v2
  gold list names Chambers vol. 8 `chambers_1840`; its pipeline key is
  `chambers_1839` (see `all_volumes_plan.md`, volume keys).

---

## 1. Masthead lines inside a picture box count

**Decision.** v6 kept the masthead lines that YOLO took into a picture box for
the masthead record, but did not read them for the date or the SUPPLEMENT
word. They are now read for both. The magazine's own issue-number form
("502.]") also counts as masthead wording in a picture box.

**Status:** built and checked. Numbers 43 → 51, dates 26 → 33, SUPPLEMENT
77 → 81.

## 2. Dates read along the masthead row

**Decision.** Saturday's masthead prints one row: "Nº 290. JANUARY [seal] 7TH,
1837. PRICE ONE PENNY". OCR returns the pieces in any order ("7TH, 1837."
before "JANUARY"). On an issue's first page the masthead lines are now put
back into printed rows: lines at the same height (within `ROW_TOLERANCE`, 0.6
of a usual line height), left to right. The seal's own lettering, read as
lines taller than `EMBLEM_LINE_HEIGHT` (1.8 times usual), is left out. A full
date read along a row (month, day, year) is used when no date in the page's
text has a year.

Between the month and the day, up to three stray tokens are allowed (the
seal's garbled lettering), but none may hold a digit or a month name. Without
that, Penny's "April 30 to May 31" read as 04-31.

**Status:** built and checked. Dates 33 → 38.

## 3. Days the seal adds a digit to

**Decision.** The seal's rim can add a digit before the day: "69TH" for 9TH,
"66TH" for 6TH. A day over 31 is never used as it stands. A two-digit day
whose last digit takes the printed ending ("9" with "TH", "1" with "ST") is
read as that last digit. Otherwise the date is dropped, not guessed.

**Status:** built and checked. Dates 38 → 42.

## 4. Turned pages

**Decision.** On some scans Document AI read the page turned a quarter turn:
its page frame is landscape while the image is portrait, so every word landed
in the wrong place. When the frames disagree, the words are turned back. The
direction (clockwise or anticlockwise) is the one that puts more words inside
YOLO's text boxes. Figure and furniture boxes are not counted: on Saturday
1840 p6 a sideways engraving chose the wrong direction.

**Status:** built and checked on all four turned pages. Starts 80 → 83,
numbers 51 → 54. Saturday 1840 p6 keeps No. 482 and its date.

## 5. Abbreviated months and ", to" ranges

**Decision.**
- A month cut short with a full stop ("AUG.", "SEPT.", "DEC.") is a month.
  The full stop is required, so "mar" or "may" alone never count.
- A supplement's range may have a comma before "to" ("December 31, 1838, to
  January 31, 1839"). It is read as a range and dated by its end, as before.

**Status:** built and checked. Dates 42 → 45 (Penny Nos. 438, 502, 792).

## 6. Masthead boxed as page furniture

**Decision.** YOLO sometimes boxes the whole masthead as one "abandon" box
(page furniture), so its words were never read. A furniture box near the top
of the page (`ISSUE_MARK_TOP`) is now the masthead when it holds both the
magazine's issue number and its masthead words: the same test as a picture
box drawn over the masthead (v6 decision 1). Running heads on inner pages
carry no issue number, so they do not pass.

**Status:** built and checked. Saturday Nos. 739 and 791 (1844): starts
83 → 84, numbers 54 → 56, dates 45 → 46, SUPPLEMENT 81 → 82. No. 791's date
is still missed: OCR read OCTOBER in Cyrillic letters.

## 7. The masthead walk stops at the top band

**Decision.** Reading down from the top, boxes are masthead until the first
article box. Past a tall opening picture, the walk could run on to the foot
of the page. On Penny No. 306 it took the picture's caption ("[Marché des
Innocens, Paris.]": "march") and an editor's note ("… the next Supplement")
as masthead. The walk now stops at the first box that starts below the top
band (`ISSUE_MARK_TOP`, 35% of the page).

**Status:** built and checked. SUPPLEMENT 82 → 83.

**Not changed:** month names still match inside longer words ("march" in
"Marché", "may" in "Mayor"). With the walk stopped at the top band this no
longer causes an error seen anywhere, so it is left alone.

## 8. Tilted masthead rows

**Decision.** On a tilted page one row's second half can fall into the next
row ("N° 345. NOVEMBER" / "18TH, 1837."). When no single row holds a full
date, each pair of neighbouring rows is also read as one.

**Status:** built and checked. Saturday No. 345: dates 46 → 47.

## Held-out test (2026-12-19)

Frozen v7 ran once on Penny 1835 (Vol. IV; Nos. 200, 207, 208), Saturday 1838
(Vols. XII–XIII; Nos. 378–380) and Chambers 1836 (Vol. V; Nos. 245–247),
three issues each. Owen chose the volumes and wrote the gold list from the
printed pages before the run. None of these texts was opened while v7 was
built.

**Setup** (no rule changed):
- **Code:** tag `extraction-v7`, with only the three volumes added to
  `magazine_rules_config.py`, as for the v5 test.
- **Gold list:** converted from Mac Roman to UTF-8 (text unchanged). Two year
  typos corrected from the printed page: Chambers No. 247 (1826 → 1836) and
  Penny No. 207 (18385 → 1835).
- **Scorer:** `score_gold.py` now also reads the v7 gold's date forms
  ("10-8-1836", "5-31-1835 to 6-30-1835"). The v5 results are unchanged.

Scores are in `evaluation/evaluating_v7_article_extraction/v7_gold_comp_eval_summary.md`
and `evaluate_v7_with_gold.ipynb`:

| | Penny 1835 | Saturday 1838 | Chambers 1836 | All |
|---|---|---|---|---|
| Gold items | 12 | 17 | 38 | 67 |
| Exact | 10 (83%) | 13 (76%) | 33 (87%) | 56 (84%) |
| Merged / split / lost | 0 / 2 / 0 | 2 / 2 / 0 | 0 / 5 / 0 | 2 / 9 / 0 |
| Boundary recall | 100% | 94% | 100% | 99% |
| Boundary precision | 60% | 89% | 73% | 73% |
| Titles | 12/12 | 14/16 | 36/38 | 62/66 (94%) |
| Issue numbers | 5/12 | 16/16 | 38/38 | 59/66 (89%) |
| Issue dates | 12/12 | 16/16 | 38/38 | 66/66 (100%) |
| Imprints complete | 3/3 | 2/3 | 3/3 | 8/9 |

Earlier held-out tests (different texts, so a rough comparison): v3 82%,
v4 81%, v5 78% exact; v5 issue numbers 18%, dates 59%.

**What went wrong:**
- **Splits (9 of the 11 errors):** headings inside an article open new
  articles. Chambers's "Turkish Improvements" and "Kay's Portraits and
  Caricatures" break at their section heads (7 and 4 pieces). Owen's notes
  say capturing them as sections is fine, but they are scored as splits.
  Penny's "Nares's Glossary" breaks at its headwords ("Black Monday",
  "Childermas Day"). Both supplements (Penny No. 208, Saturday No. 379) break
  at a section heading. Most of the 24 extra pipeline articles are these
  pieces, which is why precision (73%) is lower than recall (99%).
- **Merged (2):** Saturday "Caister Castle, Norfolk" runs into the item after
  it, and loses its title.
- **Penny No. 200's issue number:** read correctly from the masthead, then
  overwritten as 206. The extract jumps from No. 200 (pp. 185–192) to No. 207
  (p. 241). An issue's first page has no printed number, so it is filled from
  the page before (p. 193), which makes the three issues look continuous.
  Neighbour inference then votes 206, 207, 208. In a full volume issues
  follow on, so this mostly comes from the test extract skipping issues, but
  a scan with missing pages would do the same.
- **Series:** 4/10. Mostly series the gold names that the pipeline doesn't
  (e.g. Saturday "Recreations in Natural Philosophy").

## Code

- `run_extraction.read_page(mag, n, ocr)`: the per-page steps, so one page can
  be read on its own (used by `score_mastheads.py`); `extract()` loops over it.
- `layout.py`: `mark_masthead` (decisions 6, 7), `picture_masthead_lines`
  (1), `masthead_rows` (2).
- `articles.py`: `MONTH`, `DATE`, `ROW_DATE`, `MONTH_YEAR`, `month_number`
  (5), `day_number` (3), `says_supplement` (1), the row date in
  `page_metadata` (2, 8).
- `text.py`: `docai_tokens` (4).
- `magazine_rules_config.py`: the three `masthead_*` volumes over the check
  PDF; page ranges accept comma lists ("1-15,39,53-83").

## Left as they are

- Saturday No. 291, 01-14-1837 (check page 68): the seal garbles the issue
  number, which is read as 17: wrong, not missed. In the Saturday 1837 test
  volume the same issue is right, because its neighbours give 291.
- 12 dates the OCR did not read at all (fused or garbled months, show-through
  text). In a full volume, a date missed on the masthead can still come from
  another page of the issue (the running heads), but this has not been
  gold-checked for these pages.

## Next

1. OCR text evaluation.
2. The Chambers new series (1844) as its own stage (`all_volumes_plan.md`).
3. The all-volumes plan (`all_volumes_plan.md`).
