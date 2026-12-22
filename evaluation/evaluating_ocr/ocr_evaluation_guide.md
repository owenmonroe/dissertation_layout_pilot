# OCR evaluation guide

How good is the Document AI text the v8 pipeline puts into articles? This folder
answers that in two parts.

- **Part A, accuracy (this guide):** 40 text boxes are transcribed by hand,
  without looking at the OCR, then scored with character and word error rates
  (CER and WER).
- **Part B, coverage:** an automatic count of where every OCR word ends up
  across all 20 v8 volumes (see the Part B section at the end).

## The sample

`make_ocr_sample.py` (seed 2026) draws 10 boxes per layout from the held-out test
volumes (v2–v8):

| ids | layout | volumes |
|---|---|---|
| ocr_01–10 | Penny Magazine | 1835, 1836, 1838, 1843, 1844 (2 each) |
| ocr_11–20 | Saturday Magazine | 1834, 1837, 1838, 1840, 1843 (2 each) |
| ocr_21–30 | Chambers's, 3 columns | 1836, 1837, 1839, 1840, 1843 (2 each) |
| ocr_31–40 | Chambers's new series, 2 columns | 1844 Nos. 24–25 |

The sample only includes body-text boxes (role `text`, YOLO type `plain text`)
of 30–300 words, and skips repeat-scan pages. The sample holds 5,476 OCR words.

The files:

- `crops/ocr_NN.jpg`: the page around the box, with the box in a red frame.
- `transcriptions/ocr_NN.txt`: empty, one per box. Type into these.
- `ocr_sample_sheet.csv`: where each box is (volume, page, column, region and
  article ids), plus a `notes` column.
- `ocr_sample_ocr_text.csv`: the OCR. **Do not open it until all 40 are typed.**

## Transcription rules

Type **only the lines inside the red frame**. The crop shows some of the page
around the box for context. Do not type text outside the frame, or part-lines
cut by the frame's edge if most of the line is outside.

1. **Literal.** Type exactly what is printed: spelling (*connexion*, *shew*),
   capitals, punctuation, and special characters such as æ, †, ‡ and §. Don't
   fix printer's errors.
2. **Broken words are typed whole.** If a line ends in *produc-* and the next
   line starts *tive*, type *productive*. A real hyphen inside a word stays:
   *merchant-ships*.
3. **Small capitals are typed as capitals. Italics are typed as plain letters**,
   with no markers such as `*` or `_`. Document AI text carries no formatting.
4. **Illegible words are typed as `[?]`**, one per word. These words count as
   neither right nor wrong.
5. **Spacing doesn't matter.** Line breaks, double spaces and paragraph breaks
   all count as one space, and spacing around any punctuation mark is ignored
   (*word—word* = *word — word*, *be :—* = *be:—*, *“ A* = *“A*): the scorer
   treats every punctuation mark as its own token, because print spacing is
   ambiguous and Document AI is inconsistent about it.
6. **Keyboard short cuts are fine.** Straight or curly quotes, and `--` or `—`
   for a dash, are made the same in both texts before scoring. Use a plain-text
   editor so nothing gets auto-formatted (e.g. VS Code, not TextEdit rich text).
7. **Footnote markers** (*, †) are typed where they appear in the line.

If something is odd (the frame cuts a line, or there's an image or table in the
box), type what you can and write a short note in the `notes` column of
`ocr_sample_sheet.csv`.

## Scoring

```
~/anaconda3/bin/python score_ocr.py --test   # edit-distance self-tests only
~/anaconda3/bin/python score_ocr.py          # score every box that has a transcription
```

The script can be re-run as often as you like: empty transcriptions are skipped
and listed. Outputs:

- `ocr_scores.csv`: one row per box and text type, with raw edit counts.
- `ocr_summary.md`: totals overall, without ocr_05, by layout and by year, a
  table of error types, and the 10 worst boxes.
- `ocr_word_errors.csv`: every token difference, with its error type from
  `ocr_error_categories.csv` (hand-assigned against the crops).

Gold corrections made after scoring, each confirmed by Owen against the crop,
are listed in `gold_check_list.csv`.

**Two texts are scored against each transcription:**

- `raw_ocr`: the Document AI words whose centre falls inside the frame, in
  Document AI's own reading order, with line-end hyphens rejoined. This measures
  **OCR accuracy**.
- `pipeline_text`: the v8 region text, which is what the articles contain. This
  includes **pipeline effects** as well. In 4 of the 40 boxes the two texts
  differ before any transcription:
  - **ocr_05:** the pipeline region is missing 14 words, including the opening
    words of the box ("The object of the society is based on the principle of").
    Those words were assigned elsewhere.
  - **ocr_21:** the pipeline text keeps the line break inside one word
    (*produc-. tive*).
  - **ocr_22:** the pipeline region also has the line just above the frame
    ("The advantages of this establishment will be :-"), joined from nearby
    text. Against a transcription of the frame these words count as insertions.
  - **ocr_25:** the pipeline region is missing one word (*him*).

  So the gap between the two scores is the pipeline's own cost in words lost,
  added or broken. Part B measures that gap across the whole corpus.

**How the measures work:**

- **CER and WER** are the edits (insertions, deletions and substitutions) needed
  to turn the transcription into the OCR, divided by the length of the
  transcription. Totals are micro-averaged (total edits ÷ total length), so long
  boxes weigh more than short ones.
- **As printed** keeps capitals and punctuation. It shows how faithful the text
  is.
- **Normalised** lowercases the text and removes punctuation. It shows how
  usable the text is for word-based analysis such as topic modelling, and it is
  the main figure to report.
- The edit distance is the standard Levenshtein dynamic program, written in
  `score_ocr.py` and checked by self-tests. No packages beyond the Python
  standard library are needed.

## Part B: coverage

```
~/anaconda3/bin/python ocr_coverage.py   # about 30 seconds for all 20 volumes
```

**What it asks.** Part A measures whether Document AI reads words correctly.
Part B measures whether every word Document AI read reaches the pipeline's
output, and where it goes: article body, front/back matter, title, caption,
table, page furniture, a repeat-scan page, or no box at all. It needs no gold,
so it runs on every page of every frozen v8 volume (478 pages, about 814,000
words), and it can be rerun on the full-run output as a check.

**How it differs from the gold article evaluations**
(`evaluation/evaluating_v8_article_extraction/` and earlier). Those check
article *structure*: where each article starts and ends (by its first and last
words), its title, front/back matter, series, continuations, issue number and
date. They do not read the text between an article's first and last words, so
a line or box lost mid-article would not show there. Part B checks the
*completeness* of that text. The three together:

| evaluation | question | scope |
|---|---|---|
| gold article evaluations | is the text cut into the right articles, with the right fields? | test issues, hand-annotated |
| Part A (accuracy) | are the words read correctly? | 40 boxes, blind transcription |
| Part B (coverage) | does every word read reach the output? | every page, automatic |

**How it works.** For each page, Document AI's words are matched by count to
the words in the pipeline's boxes (regions CSV), grouped by each box's role.
Words are Part A's normalised words (lowercase, punctuation removed). A word
the pipeline joined across a line end ("custom") is paired with the two halves
Document AI read ("cus", "tom"). The scan's own stamp (HathiTrust lines and
library marks) is not printed text and is left out.

**Limits.**
- Matching by count cannot tell whether a word went into the *right* article on
  its page (ocr_05's line-start words, put into a neighbouring paragraph, still
  count as body text). The gold evaluations' boundary checks cover that.
- For a common word missing on a page, the line it is pinned to in
  `ocr_coverage_lost_lines.csv` is a guess; the page and the word are right.
- The kinds of lost line (OCR noise, head of page, foot of page, printer's mark,
  body of page) are set by simple rules, described in the summary.

**Outputs.**
- `ocr_coverage_summary.md`: headline, overall, by layout, build vs test, by
  volume, kinds of lost line, pages losing the most body text, and the largest
  lost lines to check on the page images.
- `ocr_coverage_pages.csv`: one row per page, words per destination.
- `ocr_coverage_lost_lines.csv`: every Document AI line with words in no box,
  with its position (x, y as shares of the page).
- `ocr_coverage_changed_words.csv`: words in boxes that Document AI did not read
  on that page.

