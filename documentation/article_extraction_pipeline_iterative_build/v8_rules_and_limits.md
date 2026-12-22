# Article Extraction — v8 Rules and Known Limitations

The rules that frozen v8 (git tag `extraction-v8`) applies, its known
limitations, and the code that carries out each rule, in one place. **v8 is
the final version of the pipeline for this project.**

The decision files tell the story version by version, with evidence:
`v2_pipeline.md` (the v2 base) and `v3_decisions.md`–`v8_decisions.md`. This
file gives the result: what is in force now. It was written from those files
and from the code itself. The code on `main` is the same as the tag apart from
the version number (`PIPELINE_VERSION = "v9"`) and the v8 test volume in
`magazine_rules_config.py`.

- **Section 1:** what the pipeline is.
- **Section 2:** the conventions every rule follows.
- **Section 3:** the rules, in the order the code applies them.
- **Section 4:** the known limitations.
- **Section 5:** the held-out scores.
- **Section 6:** the OCR evaluation: how accurate the text is, and whether
  all of it reaches the articles.
- **Section 7:** a code map, with each file, its functions, and the patterns
  and thresholds the rules rely on.

Where a rule came from is given in brackets: [v3 d1] means `v3_decisions.md`,
decision 1; [v5 A] means `v5_decisions.md`, fix A; [v7 6] means
`v7_decisions.md`, fix 6; [v8 1] means `v8_decisions.md`, rule 1.

**The articles behind the rules:** `rule_origins.md` lists, for each of
these bracketed rules, the specific page, article or printed element that
prompted it during gold-list testing. It is also the place to see the
different forms articles take in these magazines (epigraphs, sign-offs,
stacked headings, untitled fillers, numbered parts, supplements), since each
form shaped a rule decision.

---

## 1. What the pipeline is

```
volume PDF ──► page images (300 DPI)
           ──► DocLayout-YOLO: layout boxes (title, plain text, figure, caption, abandon, table)
           ──► Google Document AI: OCR words with positions
           ──► extraction (rule-based, this repo): pages, articles, regions, imprints, index check
```

- **The models find boxes and read words. The rules decide what they are.**
  Everything after YOLO and Document AI is deterministic and rule-based:
  - which box is a title;
  - where an article starts and ends;
  - what is a source line, a footnote or a masthead;
  - which issue a page belongs to, and its number and date;
  - what belongs to a series.
- **One command runs a volume:** `python pipeline/run_volume.py --volume <key>`.
  Extraction alone:
  `python pipeline/yolo_output_article_extraction/run_extraction.py --volume <key>`.
- **Output:** `output/article_extraction/v8/<volume>/`, plus all volumes in
  `output/article_extraction/v8/articles.sqlite`. Nothing is edited by hand.
- **Magazines:** four entries in `magazine_rules_config.py` (`MAGAZINES`):
  - the Penny Magazine;
  - the Saturday Magazine;
  - Chambers's Edinburgh Journal, 1832–1843;
  - Chambers's Edinburgh Journal, new series (1844), `chambers_ns` [v8].
- **Volumes run with v8:**
  - **nineteen at the freeze:** the fifteen build and test volumes (three
    issues each), the three v7 held-out volumes, and the Chambers 1844 build
    issue;
  - **plus the v8 held-out test** (Chambers 1844, two issues).

  They are listed in `magazine_rules_config.py` (`VOLUMES`) and
  `evaluation/full_build_test_texts_sample.md`. The study covers 1832–1844 for
  all three magazines (`all_volumes_plan.md`).

## 2. Conventions every rule follows (Owen)

- **Printing conventions, not page fixes.** Rules come from how the magazines
  are printed: dashes after heads, centred rules between items, continuation
  wording, position and type size. They must generalise to many more, and
  more complex, volumes. A miss that only one page shows stays a known miss.
- **One rule at a time.** Each rule is decided, then built, then checked on
  every seen volume before the next one is started.
- **Nothing else may move.** A new rule is checked against every earlier
  volume: their output must stay the same, apart from changes the rule is
  meant to make.
- **A printed line proves a new item, but a missing line proves nothing.**
  Lines rarely fall inside articles, but many real articles have none.
- **Captions stay captions.** An illustration caption is never front matter.
  It becomes a title only in the narrow case in 3.6.4.
- **Dashes:** a dash can appear in text, titles and front matter. It is a
  sign-off only at the end of an article.
- **Front matter** is one category: headers, subtitles, genre labels, bylines,
  source lines, epigraphs and continuation notes. Front matter never starts a
  new article.
- **Series vs continuation** (v3 d8, v4 rule 3):
  - **Continuation:** one piece carried on. It keeps the same title apart from
    a part number or a note ("SECOND ARTICLE.").
  - **Series:** a recurring leader over different subjects.
  - **Both** can apply to one article.
- **Footnotes** belong to the article carrying their mark, not to the
  nearest article. A footnote is always back matter, even when its mark is
  on the title (Owen, 2026-12-22; Chambers 1844 "Beau Brummell").
- **Errors to live with.** A split at a heading inside an article, or a front
  or back matter piece left in the text, loses no text, so these are accepted
  rather than chased with narrow rules (Owen, v8).
- **Dates are numeric:** `MM-DD-YYYY`, or `MM-YYYY` for an issue dated by
  month only.
- **Every number comes from the scripts.** Frozen versions are never
  overwritten.

---

## 3. The rules in force, in the order the code applies them

The extraction runs in three stages:
1. **Page by page:** `run_extraction.read_page`, which calls `layout.py`,
   `text.py` and `rules.py`. Nothing from other pages is used, so one page can
   be read on its own (the masthead check does this) [v7].
2. **Across pages:** duplicate scans, then the issue rhythm (8 or 16 pages).
3. **Across the volume:** articles (`articles.segment`), then series and
   continuations (`series.py`), the volume index (`volume_index.py`) and the
   issue-number checks.

### 3.1 Boxes and their roles (`layout.py`)

1. **Duplicate boxes are dropped.** A box at least 80% covered by
   higher-scoring boxes is set aside (`dropped`).
2. **Roles from YOLO's labels:**

   | YOLO label | Role |
   |---|---|
   | title | title |
   | plain text | text |
   | figure | figure |
   | figure / table / formula caption, table footnote | caption |
   | abandon | furniture (running heads, page numbers, margins) |

3. **Columns:** the text area is split into the magazine's column count
   (Penny, Saturday and Chambers 1844: 2; Chambers 1832–1843: 3). A box
   covering at least 20% of two or more columns spans them.

### 3.2 Words into boxes, and text YOLO missed (`text.py`)

1. **Turned pages** [v7 4]: when Document AI read a page a quarter turn round
   (its page frame landscape, the image portrait), its words are turned back.
   The direction chosen is the one that puts more words inside YOLO's text
   boxes; figure and furniture boxes are not counted.
2. **Each Document AI word goes to the box containing its centre**, the
   smallest one if several do. A word up to 30 px above or below a content box,
   within its width, joins that box. Document AI's own line grouping and word
   order are kept. [v2]
3. **Column rules read as characters** (`| I l / ¦`) are ignored.
4. **Lines no box contains** (`recover_unboxed`) [v2 d8, v3 d5, v4 rule 1]:
   - **The scan's watermark** (HathiTrust and Google stamps) is never text.
   - **An all-capitals line of 2 or more words with no box** becomes a heading.
     If it sits level with a figure, or just above or below a figure with no
     caption box (within 60 px), it is that figure's **caption** instead
     (`beside_figure`).
   - **A block of 2 or more unboxed lines** in a column, reading as prose,
     becomes a new text box.
   - **A narrow strip of about one word per line** at a box's side is
     line-end words cut off by page tilt. They rejoin that box's lines
     (`rejoin`).
   - **A single lost line** next to a paragraph box becomes its first or last
     line.
   - **The rest** stays unboxed and is recorded in the pages table
     (`unboxed_text`). It is still read for masthead wording (3.5).

### 3.3 Cleaning each text box (`text.py`)

These run in order:
1. **A heading swallowed at the top of a box** (`split_headings`) [v3 d5]: a
   centred all-capitals first line of a paragraph box becomes a heading box
   of its own. Tables excepted.
2. **A footnote swallowed at the foot of a box** (`split_footnote_tails`) [v4
   rule 5]. The footnote becomes a box of its own when:
   - a line opens with a mark and a capital (`* † ‡ • +`);
   - the box has at least 3 lines above that line;
   - the footnote is at most 8 lines long;
   - its type is smaller (median line height under 0.92 of the lines above).
3. **OCR noise after the last sentence** (`strip_junk_tails`) [v5 B]. Up to
   three short final lines (4 words or fewer) are dropped after a finished
   sentence when each line:
   - opens with no capital, quote, bracket, dash or mark;
   - has no comma or semicolon;
   - is noise: a word mixing digits and letters ("19VO"), letters outside the
     Latin script, or only words of 4 or more letters that the OCR reads fewer
     than twice in the whole volume.
4. **A heading swallowed at the foot of a box** (`split_heading_tails`) [v5
   A]. The box's last line becomes a heading box when:
   - it is in capitals, after a finished sentence;
   - it doesn't open with a dash, "VOL" or a footnote mark;
   - it is centred, or runs on into the next box on the same printed line;
   - the next box is text, or a title when the line has no closing stop.

   Capitals set left or right are sign-offs ("CRABBE.") and are left alone.
5. **Printer's marks** (`clean_marks`) [v2 d8]:
   - removed: a signature or "VOL. I." after the last sentence, and a stray
     "02" before a lowercase word;
   - restored: an opening quotation mark read as "44" or "66" becomes “.
6. **Empty boxes** are dropped. These are boxes with no OCR words, or a
   duplicate box whose words went to the other box.
7. **Content YOLO set aside** (`promote_content`) [v3 d3]. An `abandon` box
   becomes text when it:
   - has 12 or more words;
   - lies inside the text area, between 8% and 95% of the page height;
   - is in one column;
   - is in body-size type (line height at least 0.85 of the body's);
   - is not a footnote, imprint or watermark.

   This recovers untitled poems.

### 3.4 Printed rules (`rules.py`) [v2 d4, v3 d1]

- **What counts as a rule:** a solid horizontal line of ink in the page
  image, at least 60 px long and under 60% of the text width, with clear space
  above and below. Detections a few rows apart are one tilted rule.
- **It must be centred in its column,** within 12% of the column width. This
  leaves out table totals, footnote rules, and underlines under titles or
  captions.
- **Ignored:**
  - lines inside a figure;
  - total lines inside a table (a box of figures);
  - lines under a title, caption, figure or table.
- **A rule through a text box** splits it, unless only one line is above it
  (a heading's underline).
- **The rule above a footnote** separates nothing. It only marks the
  footnote as `under_rule`, as does a set-aside box just under a rule.
- **Otherwise,** the rule marks the box above as `rule_below` and the text
  box below as `rule_above`.

### 3.5 Issues: mastheads, numbers and dates (`layout.py`, `articles.py`, `run_extraction.py`)

1. **An issue starts** on a page whose top 35% (`ISSUE_MARK_TOP`) holds:
   - **masthead wording** ("PUBLISHED EVERY", "PRICE ONE/TWO/THREE",
     "No./№/NUMBER" with a figure, "UNDER THE DIRECTION", "SOCIETY FOR THE
     DIFFUSION") in a box of 40 words or fewer; or
   - **the same wording in a line YOLO drew no box for** [v8 1]. Chambers
     1844's "No. 23. NEW SERIES." has no box, and its ribbon title is read out
     of order; any masthead can lose a line this way; or
   - **a picture box of any length** holding masthead wording, or the
     magazine's own issue-number form together with its masthead words
     [v6 1]; or
   - **a furniture box holding both the issue number and masthead words**
     [v7 6]: YOLO sometimes boxes the whole masthead as page furniture
     (Saturday 1844 Nos. 739, 791). Running heads carry no number, so they
     don't pass; or
   - **the magazine's name in large type** (at least 70 px tall). In a picture
     box the name counts only if the box is masthead-sized (under 30% of the
     page height) or has other masthead wording [v6 2]. "EDINBURGH OURNAL",
     with the J lost by OCR, counts [v6 4].

   `issue_evidence` records which of these marked the start.
2. **An issue number at the foot of the page** (`mark_foot_issue`) [v5 C].
   "No. N." alone below 85% of the page height, as its own box or the end of
   the column's last line, marks an issue start and gives its number. It is
   taken out of the text. The Penny prints its numbers this way from 1841.
3. **The masthead's extent** (`mark_masthead`): reading down from the top,
   boxes are masthead while they hold masthead wording or no real word. A
   figure near the top (within 12%, under 30% of the height) is the masthead
   image. The walk stops at the first article title or full paragraph (120 px
   or taller), and at the first box starting below the top band [v7 7]. The
   row of short boxes across the top (number, date, price) stays masthead
   even below the first title [v3 d2].
4. **The masthead record** (`masthead_text`): the masthead boxes, plus the
   masthead lines inside a picture box down to its last masthead-wording line
   [v6 7]. Those picture lines are also read for the date and the SUPPLEMENT
   word [v7 1]. A picture holding only the magazine's name records nothing.
5. **The issue rhythm** (`issue_rhythm`) [v6 5, v8 1]. Each magazine has an
   issue length (`issue_pages`): 8 pages, or 16 for Chambers 1844.
   - **Drop:** a start found only by the name, and not one issue length after
     the last start, is dropped.
   - **Fill:** a gap longer than an issue gets a start one issue length on, if
     that page's printed number (when read) is a first page (1, 9, 17, … or 1,
     17, 33, …).
   - **Keep:** starts from masthead wording or a foot number are kept wherever
     they fall, so monthly supplements can break the rhythm.
   - Duplicate scans don't count.
6. **The issue number** (`issue_number`), from the masthead lines, in this
   order:
   1. the magazine's own format: Penny "270.]" (OCR may read the bracket as
      3, 1, l or I), Saturday "Nº/№ 482", Chambers "NUMBER 414", "No. 1." or a
      Roman numeral "No. CCLXXIV." [v3 d2, v5 H];
   2. a line that is only a number;
   3. a bare Roman numeral of two or more letters ("CV.") [v6 3];
   4. the shared forms.

   Years (1700–1899) are never issue numbers. On an issue's first page the
   unboxed lines are read with the masthead, so a number line with no box
   still gives the number.
7. **The issue date** comes only from the masthead and the running head (top
   8%). Footnotes are never used [v3 d2].
   - **Masthead rows** [v7 2]: on an issue's first page the masthead lines
     are put back into printed rows, left to right (lines within 0.6 of a line
     height of each other). Lines over 1.8 times the usual height (a seal's
     lettering) are left out. A full date read along a row is used when no
     date in the page's text has a year. Up to three stray tokens may sit
     between month and day, but none holding a digit or a month name.
   - **Tilted rows** [v7 8]: when no single row holds a full date, each pair
     of neighbouring rows is read as one.
   - **Days the seal adds a digit to** [v7 3]: a day over 31 is never used as
     it stands. A two-digit day whose last digit takes the printed ending
     ("69TH" → 9) is read as that digit; otherwise the date is dropped.
   - **Month forms** [v7 5]: a month cut short with a full stop ("AUG.",
     "SEPT.") counts; "mar" or "may" alone never does.
   - Ordinals ("18TH") are allowed.
   - A range ("May 31 to June 30, 1836", also with ", to") takes its second
     date.
   - A month and year alone gives `MM-YYYY` [v4 rule 1].
   - A date with no year takes the year from the issue's own running heads
     [v5 C], or else from the issue before.
8. **Sequence checks** (`check_issue_numbers`, `infer_from_neighbours`) [v3
   d2]:
   - **Issues that follow on** (printed pages run straight on) must go up by
     one. An unread or out-of-sequence number is filled from the run's
     majority and noted "inferred".
   - **A number one OCR-confusable digit off** (3/8, 6/8, 0/8, 1/7, 5/6, 0/9)
     is corrected and noted.
   - **Other gaps, restarts and missing numbers** are flagged in
     `issue_check`.

### 3.6 Articles (`articles.segment`)

#### 3.6.1 Before the walk

- **Reading order** (`order_regions`): the page is cut into bands at boxes
  that span columns. Within a band, columns are read left to right, each top
  to bottom. A spanning box is read between its bands.
- **Duplicate scans** (`duplicates.py`) [v2 d9]: a page sharing 60% or more of
  its words with one of the six pages before it is a repeat scan. It is left
  out of the articles and recorded as `duplicate_of`.
- **Supplements** [v4 rule 2]: an issue whose masthead or running head says
  "SUPPLEMENT" is a supplement issue. Its articles get `supplement = 1`.
- **"SECTION N." joined to its heading** (`join_section_numbers`) [v5 F].

#### 3.6.2 The walk, box by box

The content boxes of all pages are walked in reading order. Articles never
run across issues: a new issue closes the current article. The code checks
each box in this order, and the first check that fits decides the box:

1. **Imprint on an issue's last page:** below 60% of the page, a box matching
   the magazine's imprint wording ("LONDON:", "PRINTED BY", "PUBLISHED BY",
   "CHARLES KNIGHT", "JOHN WILLIAM PARKER", "BRADBURY AND EVANS", …) is
   `imprint`, even when YOLO called it a figure or furniture. A publisher's
   announcement is imprint too: selling wording such as "ready for delivery",
   "price … pence", "sold by" or "monthly parts". So is what follows them,
   until a title.
2. **Caption fixes:**
   - a caption over 25 words is text;
   - a caption introducing what follows (ending in ":—"), or on a page with no
     figure, is text;
   - for an all-capitals caption, see 3.6.4.
3. **Furniture after all:** a title or text box with no letters is
   furniture. So is a text box of 3 words or fewer below 88% of the page (a
   printer's signature).
4. **"To be continued"** (6 words or fewer) is back matter, and it closes the
   article.
5. **Footnotes:** a box opening with `* † ‡ • +` is a footnote, including a
   YOLO "title" like "* Belzoni". "§" with a number is a section heading
   instead [v4 rule 4]. A capitals title carrying a mark ("MANAGEMENT AND
   MISMANAGEMENT.*") is a title [v5 E]. The footnote's owner
   (`footnote_owner`) [v3 d7] is:
   1. the nearest article up the footnote's column whose text has the same
      mark;
   2. else any article on the page with the mark;
   3. else the article directly above it in its column.
6. **YOLO titles that are not headings:**
   - a "title" that doesn't read as a heading (under 60% of its content words
     capitalised) is text;
   - the magazine's name away from an issue start is furniture (a running
     head);
   - a title inside an article is text (`inside_article`) [v3 d10, v6 6]:
     after a paragraph ending in a colon, in parentheses, a mixed-case
     quotation, a sum ("L.466,089"), or in Chambers a mixed-case heading in the
     same run of boxes. "No." in a capitals heading doesn't make it mixed case.
7. **Text promoted to a title:**
   - a heading printed with its part number ("THE TOWER OF LONDON.—No. I.");
   - a name, number and subject on one line ("PUBLIC IMPROVEMENTS.—No. II.,
     PROVINCIAL TOWNS.");
   - "No. N." with its own subject directly under a heading
     (`numbered_title`) [v4 rule 3];
   - an all-capitals text box of 2–15 words, unless it is a byline under the
     title.
8. **Initials sign off:** a title box holding only initials ("D. C.") is back
   matter of the article above, and closes it.
9. **Numbered sections** ("SECTION 1. …", "CHAPTER 2. …") are never a title
   [v5 F]. Under the title they are front matter and the first subsection.
   Later they stay in the text and are listed in `subsections`.
10. **Inside a supplement,** with no printed rule before it, a heading is a
    section of the one long article: kept in the text, listed in
    `subsections` [v4 rule 2].
11. **A title box:**
    - **as front matter:** directly after the title, before any text, a
      second title box is front matter when it is one of these:
      - a bracketed source, a quotation, "BY …", "Continued" or "Concluded";
      - a generic heading ("INTRODUCTION.", "SECOND ARTICLE");
      - a genre label, the whole heading: "A" or "AN", up to two words, then
        tale, story, sketch, legend, fable, romance, narrative, anecdote,
        allegory, parable, ballad, poem, fragment or reminiscence ("A TALE.",
        "AN ENGLISH VILLAGE SKETCH."; not "A TALE OF THE SEA") [v8 2];
      - "PART THE SECOND.";
      - any heading after front matter has begun (a subtitle after a byline);
      - an unboxed line under a title that ends in a full stop [v3 d5, v4
        rule 3].
    - **as the title running on:** otherwise a second title box joins the
      title (and may then be read as a series leader, 3.7).
    - **as a new article:** otherwise a title box **starts a new article**.
12. **A table:** a box YOLO calls a table, or one of 8+ words with at least 30%
    of words holding figures and hardly any running prose. It stays with its
    article but out of its text.
13. **A text box:**
    - **"§ N. …"** opening it is a subsection (it stays in the text) [v4 rule
      4].
    - **Front matter right after the title** [v3 d5]:
      - a byline (FROM / BY, or "[From …", up to 10 words);
      - a bracketed line, or a continuation note;
      - a capitals subtitle of up to 4 words;
      - a short line centred under the title, narrower than the paragraph
        after it, up to 14 words and 2 lines (`centred_under_title`);
      - an epigraph, up to 130 words (`is_epigraph`): the next box opens in
        capitals as a first paragraph does, or the box signs itself off as a
        quotation and runs on.
    - **Back matter:**
      - a box under a printed rule with an asterisk in its first words (an
        OCR-garbled footnote);
      - a bracketed editor's note after text, which also closes the article.
    - **What starts a new article** (otherwise the box continues the current
      one):
      - a **run-in head** (see below);
      - an **opening word in capitals** after a finished sentence, with a
        20 px gap or a column or page break before it (`new_item`), and not
        after a colon;
      - a **printed rule** above it, when the box above finishes its sentence
        (`ruled`). A short source line under the rule stays back matter;
      - a **recovered `abandon` box** (a poem) after a finished sentence.
    - **Run-in head** (`run_in_head`) [v2]:
      - **what qualifies:** 2–8 words opening the paragraph, ended by a stop,
        "?" or "!" and/or a dash, followed by a capital ("Animal Sagacity.—In
        the …", "THE WASP. The manners …"). So does one capitals word of 4+
        letters ("FOWLS.").
      - **case:** without a dash the head must be in heading case. With a
        dash, half its content words capitalised is enough ("Science preceding
        Art.—").
      - **not heads:** abbreviations ("MR.", "St.") and initials ("LL.D.").
      - **missing stop:** 3–8 capitals words before a normal word count, when
        OCR lost the stop.
    - **A run-in head is only a subsection** (no new article):
      - in a titled article that opens on it;
      - in Chambers (both series, `run_in_capitals_only`), when it is mixed
        case;
      - in an article already divided by heads, or a titled Chambers article,
        with no gap or break before it;
      - after a colon;
      - in a supplement.

      A paragraph with its own dash sign-off is always an item.
    - **Prefixes on the first paragraph:** a bracketed source or "Concluded
      from No. I." opening the first paragraph is cut off as front matter
      (`FRONT_PREFIX`).
    - **Endings:**
      - a paragraph ending "To be continued" closes the part. The note, and
        any source printed before it, are back matter (`close_continued`);
      - a **dash sign-off** at the end of a box is cut into back matter and
        closes the article (see 3.6.3).
14. **A figure** joins the current article, or opens one if there is none.

After each page:
- **Captions** attach to the nearest figure.
- **A bracketed caption printed inside a figure box** ("[Restored View of
  Pompeii.]") is recorded.
- **Footnotes and "To be continued" that YOLO set aside as furniture** are
  attached as back matter (`attach_furniture_matter`). In Chambers 1844 this
  rescues most footnotes.

#### 3.6.3 Sign-offs and sources (back matter)

- **Dash sign-off** (`attribution`) [v2, v3 d6, v4 rule 6, v5 G]:
  - **Where:** only at the very end of a box, after `.!?",;:)` and one to
    three dash characters (`— – ‒ ― − ⸺ ⸻ -`). "_" and "~" don't count.
  - **What:** a capitalised phrase of up to 6 words in title case, or 2–12
    words with at most 2 lowercase words (not in verse).
  - **"From …":** a phrase opening "From" may run to 25 words and name a work
    in quotes, if at least 2 words after "From" are capitalised.
  - **Not sign-offs:** "—No. II." (a heading's number); a phrase containing a
    word broken across lines.
  - **Effect:** a sign-off ends the article.
- **Source without a dash** (`no_dash_source`): a 2–8 word title-case final
  phrase of the last paragraph ("…all was calm. Elliot's Letters from the
  North of Europe.").
  - Hyphenated words are allowed, without "." or "," inside them.
  - It is recorded as back matter but doesn't end the article.
- **A source on its own last line** (`last_line_source`) [v3 d6]: 1–8 words,
  capitalised, alone on the box's last line, set at least 30% in from the
  left, after a finished line ("Sterne.", "Crabbe.").
- **Short source boxes** after the text (`close_back_matter`): up to 8 words
  in title case, or initials with a date ("D. C. July, 1832.").
- **A sign-off boxed as a title:** a short title-led "article" of 12 words or
  fewer, straight before another titled article, is the previous article's
  sign-off ("WILLIAM CHAMBERS. / EDINBURGH, 1st February, 1832.").

#### 3.6.4 Titles, figures and captions

- **An all-capitals YOLO caption** becomes a title only when all of these
  hold [v3 d4, v5 D]:
  - no title has opened the article;
  - no title follows before the text;
  - the next text doesn't start mid-sentence.

  This is the rule made for "THE MOLE.". A caption found by its place at a
  figure (3.2) is never a title.
- **Under a recurring series leader,** a capitals caption below the heading
  is the piece's title ("BRITISH ANIMALS." / "THE DORMOUSE.").
- **An illustration heading the page** (before any of the article above), or
  carrying its own heading ("BRITISH ANIMALS."), belongs to the article below
  it [v2].
- **An illustration never stands alone as an article** (`move_lone_figures`)
  [v3 d11]. It goes to the next article in the issue.
- **A title printed inside a figure box** gives an untitled article its title
  (`figure_title`) [v3 d11, v4 rule 1]. On an issue's first page it is read
  after the last masthead mark. A full-page masthead picture with no article
  text gives none. Names with "MAGAZINE" or "JOURNAL" are never titles.
- **Title tidying:**
  - a bracketed note in a title ("VAN DIEMEN'S LAND. [Concluded from our
    last.]") is moved to front matter;
  - a trailing "Concluded." or "Continued." is moved to front matter;
  - trailing stops are removed.

#### 3.6.5 Final passes over the articles

1. **Rejoin fragments** (`rejoin_fragments`) [v3 d1]: an untitled article
   with no front matter joins the article before it in the same issue when it
   starts mid-sentence. That means the article before ends on a hyphen or an
   unfinished sentence, or this one starts in lowercase with no printed rule.
   An article closed by a sign-off or "To be continued" takes nothing.
2. **Supplement front sections:** a section heading under a supplement's
   title stays front matter and is listed first in `subsections` [v4 rule 4].
3. **Close back matter** (3.6.3).
4. **Article type:** `editorial_notice` for titles that are only "NOTICE",
   "ERRATUM", "TO CORRESPONDENTS" or "NOTICE TO …", plus Saturday's "COMMITTEE
   OF GENERAL LITERATURE" notices. Everything else is `article`. "Notice of …"
   (a biography) stays an article.
5. **Numbering:** articles are numbered `<volume>_NNNN` without gaps, in
   reading order.

### 3.7 Series and continuations (`series.py`) [v2 d3, v3 d8, v4 rule 3]

`series` and `continues_article_id` are independent fields. A piece can have
both.

**Series** (`assign_series_leaders`, `series_of_recurring_titles`, `read_parts`):
- **Stacked headings:** two heading boxes, where the first (the leader)
  becomes the series and the rest the title. The leader box gets the role
  `series_heading`. An unboxed second line under a heading with no full stop
  is the title running on, not a leader. A genre label as the second heading
  is front matter instead (3.6.2, 11) [v8 2].
- **A leader inside an illustration box** above the title ("BRITISH
  ANIMALS.").
- **A numbered caption over the picture** ("A BRIEF HISTORY OF THE FINE ARTS.
  VIII.") is the series and its part. It stays a caption too [v5 F].
- **A leader printed alone,** recurring: a series heading whose title may
  come from its continuation ("COLUMN FOR THE BOYS." → Archery).
- **A leader run into one title box** ("BIOGRAPHIC SKETCHES. DR. ADAM."), when
  the opening recurs in two issues over different subjects, or is a known
  recurring leader.
- **Name, number and subject in one heading** ("PUBLIC IMPROVEMENTS.—No. II.,
  PROVINCIAL TOWNS."): series "Public Improvements", `series_part` II.
- **A leader carrying its number** ("ON WILLS. No. IV"): series "On Wills",
  part IV.
- **A number on the series heading** ("THE NATURAL HISTORY OF THE MONTHS. I.
  JANUARY.") or opening the title under a leader ("I. NATURE OF GEOLOGY.", "No.
  V. LITTLE MUSGRAVE …") is `series_part`.
- **A title recurring alone** in two or more issues, not linked as one piece,
  is a series ("THE WEEK").
- **Evidence:** a leader seen in one issue only is marked a **candidate** in
  `series_evidence`. Recurrence is counted within the pages run together.
- **The volume index** can extend a printed series heading to pieces with no
  heading of their own (3.8).

**Continuations** (`read_parts`, `link_continuations`, `mark_continuations`):
- **Part number:** from the title ("ON GARDEN HERBS. I.", "KNIGHTS OF
  MALTA.—No. III.", with at least 2 words before the number), or from front
  matter ("Second Article.", "PART THE SECOND.") → `part`.
- **Opens a part:** "Continued" or "Concluded" in front matter; "in our
  first / last / former number" in the first 300 characters; or part 2 or
  later.
- **Closes a part:** "To be continued" or "To be concluded" in back matter,
  or part I. Part I implies more to come even if nothing is printed.
- **Linking:**
  - when one side has continuation language: the same title, or the same
    series and title (part numbers ignored), most recent earlier part first;
  - failing that, an opening part joins the latest unfinished part sharing a
    distinctive title word of 6+ letters.
- **Recorded without a link:** `continued_from` and `to_be_continued` record
  what the page says or implies, even when the other part wasn't run.

### 3.8 The volume index (`volume_index.py`) [v2 d4, v3 d8]

- **Parsing:** the printed index is read from the PDF's text layer (PyMuPDF),
  in three columns with a hanging indent. A line at the left margin, or one
  starting with a capital after an entry that ended on a page number, starts
  an entry. The list of illustrations is left out.
- **Printed pages:** each scanned page's printed number, where read; pages
  with no number read are counted on from their neighbours (`printed_pages`).
- **Matching:** each entry is matched to the articles on the printed pages it
  cites. It compares the first 5 letters of each word of 4+ letters, with
  generic words left out, and title words count twice.
- **Output:**
  - `index_check` rows: `matched`, `shared` (two entries matched one article,
    possibly merged items) or `unmatched`;
  - each article's `index_entries`.
- **Series:** an entry headed by a printed series name extends that series to
  the pieces it names (`extend_series`). `index_group` records the group.
- **The index never changes article boundaries.**

### 3.9 Output and versioning (`run_extraction.py`)

- **Tables:** `pages`, `articles`, `regions`, `imprints` and `index_check`,
  as CSVs and in `articles.sqlite`. Every row carries `pipeline_version`,
  `volume` and `magazine`. Columns are described in `v2_pipeline.md` section 5, plus
  later additions:
  - `part`, `continued_from`, `to_be_continued`, `index_group` (v3);
  - `supplement` (v4);
  - `issue_evidence` (v6).
- **Check images:** `reading_order/` shows each page with its boxes coloured
  by article. `figures/` holds figure crops. `run_info.json` records the
  commit and whether the code had uncommitted changes.
- **Freezing:** `PIPELINE_VERSION` decides the output folder. Versions in
  `FROZEN_VERSIONS` (v1–v8) refuse to be written to.
- **Regression check:** `check_verified.py` re-extracts the five hand-verified
  1832 pages (`verified_pages.json`) and compares their articles.

---

## 4. Known limitations

These are accepted misses under the rules above. Each is a gap in what the
printed signals can show without italics, a dictionary or reading the
content, not an untested case.

### 4.1 Inputs: OCR and layout

- **No italics.** Document AI gives no style information, so heads and
  sources known only by italics are missed. Penny 1843's italic run-in titles
  depend on their dash, and "Pekin." lost its dash.
- **OCR noise and scrambling.**
  - Heavy page tilt can scramble a head or footnote.
  - OCR can mix words across columns ("Binns on Sleep", "Naval and Military
    Gazette").
  - Decorative series headings are garbled (Saturday 1843 "Royal Residences
    of Scotland"), as is Chambers 1844's ribbon title ("CHAMBERS JOURNAL
    EDINBURGH").
  - A full-width line of real-looking noise words can't be told from text
    without a dictionary (Saturday 1843 p11).
  - The OCR itself is accurate (0.67% normalised word error rate) and
    almost all of it reaches the articles; see section 6.
- **Distorted scans.** Chambers 1843 p9 is badly distorted and drove no rule.
  Its "Tact." has no title.
- **Printed rules can be missed.** `rules.py` needs a solid line of 60 px or
  more, centred in its column. Short, broken or faint lines aren't detected.

### 4.2 Article boundaries

- **Untitled pieces with no printed signal merge into the item before.** A
  filler with no title, no run-in head, no printed rule and no sign-off
  before it can't be told from the paragraph above. Examples: Saturday 1843
  p15; the Epictetus quote under the colossal statue picture, Saturday 1843
  p7; Saturday 1838 "Caister Castle" (v7 test). The index check may flag
  these.
- **Section headings inside articles split them.** This is the main error
  left (Owen: an error to live with, since no text is lost). A heading YOLO
  boxed as a title, inside an article, starts a new article when nothing
  marks it as inner. Examples:
  - Chambers 1837 "ENGLISH AND FRENCH.", "5. DRESSING FOR COMPANY.";
  - Chambers 1836 "Turkish Improvements" (7 pieces) and "Kay's Portraits"
    (4 pieces), Penny 1835 "Nares's Glossary" at its headwords, and both v7
    test supplements at a section heading;
  - Chambers 1844 "JEAN DE NIVELLE." (the song's heading under "No. IV. JEAN
    DE NIVELLE.").

  There is no general subsection rule (Owen). These pieces are why boundary
  precision runs below recall.
- **A printed rule at a sentence start inside an article** (a section break)
  splits it, since it looks the same as a rule between items. Examples:
  Saturday "On Garden Herbs", two Chambers cases.
- **A rule under a caption doesn't count as an item rule,** because
  mid-article pictures have them (Penny 1832 p4). So an item that starts
  under a captioned picture can merge (Saturday 1843 p7).
- **Verse can split articles.** A verse line read as a sign-off just before a
  heading ends the article: Boswell's quoted play at "Flaw-Finder.", and
  articles with verse in the v5 test. A poem whose epigraph is read as text
  opens a new untitled article at its first capitals word, leaving its title
  behind (Chambers 1844 "The Bridge of Sighs", v8 test).
- **Penny's run-in titles can merge** (Hudibras / Practical Philosophy, v5
  test).
- **A heading opening a box with nothing to mark the end before it** stays a
  section head ("PARODY ON…", Chambers 1837 p31).
- **Lost items:** two Chambers 1840 articles (v5 test), Saturday's chess
  problems, and small-type notices ("END OF THE EIGHTH VOLUME.", 5 words, under
  the 12-word promotion limit).

### 4.3 Titles

- **A title broken over two boxes** can be read as series plus title: "Rural
  and Domestic Life / In Germany", "The Forbidden Fruit / or, Eve's Apple
  Tree of Ceylon" (the website shows the second as "Or, Eve's Apple Tree of
  Ceylon").
- **A title over a subtitle that isn't a genre label** is read as a series
  leader over a title: Chambers 1844 "RECOLLECTIONS OF AN ITALIAN." / "ARREST
  OF THE ABBÉ BARTHÉLEMY.*" (v8 test). Without seeing whether the first
  heading recurs, the two readings can't be told apart. Run on whole volumes,
  recurrence will show which leaders are real series.
- **A title inside the masthead picture box,** garbled by OCR, is lost:
  Saturday 1837 "The Alligator".
- **Footnote marks stay on titles** ("GEOGRAPHICAL DISCOVERY IN 1843.*").
- **Untitled fillers** have no title. They are shown by their opening words,
  and `index_entries` may give them a subject.

### 4.4 Front and back matter

- **Front matter written as ordinary prose or verse,** with no marker (an
  editor's introduction, an epigraph run into the first paragraph), stays in
  the text. Accepted misses: "London, May —, 1835.—"; the Saturday Calendar;
  Chambers 1844's dateline "MAY, 1844." and the Jean de Nivelle epigraph.
- **Some sources are missed:**
  - short sources with no dash ("Milner.", "Guizot.");
  - "From …" sources whose dash OCR lost ("From Observations on the
    Preservation of Hearing…");
  - "…his. Newspaper paragraph.", which reads as an ordinary sentence;
  - small initials ("H.", "A. C."), which were not looked at, as agreed.
- **Footnotes whose mark OCR lost** are not found by place, because a
  place-based rule took poems and notices. Known misses: Penny 1836 p23
  (Hentzner), Penny 1838 p12 and p19, Saturday 1834 p14. Where OCR drops the
  mark in the text and two articles share a column, the footnote can go to
  the wrong one.
- **A footnote runs into the next box** when it quotes verse: the verse is
  read as article text (Chambers 1844, Jean de Nivelle).

### 4.5 Series and continuations

- **Later pieces under one leader** printed without their own heading
  ("Remarkable Cases of Circumstantial Evidence", "Last Century Anecdotes")
  are not put in the series, because the end of such a group can't be found
  reliably. The index extends a series only where its OCR parses.
- **The compiler's index categories** (*Poetry*) are not used. The later
  indexes' text layers are too scrambled, and Chambers' index is arranged
  differently.
- **Recurrence is counted within the pages run together.** With a few issues
  a volume, many leaders stay "candidate" until whole volumes are run.
  Continuation links across volumes don't exist yet.
- **"To be continued" known only from the volume** (a later part follows, but
  the page says nothing) can't be found: Chambers 1844 "Facts About the
  Chinese", third article (v8 test).
- **An edge case kept as built:** "On Dioramic Painting. II. Portable Diorama"
  is a continuation, not a series.

### 4.6 Issues and metadata

- **Printed page numbers are often unread** in Chambers 1844: YOLO boxes them
  as titles or draws no box (read on 2 of 16 build pages, 1 of 32 test
  pages). Unread numbers are counted on from the ones read, which is safe
  while scans run straight on. A missing or repeated scan makes the count
  wrong without a sign, and then issue-number inference and the index check
  can go wrong.
- **An unread issue number** is filled from its neighbours only where the
  printed pages run straight on. Saturday 1837 No. 291 is inferred this way.
  The same inference can overwrite a right number when issues are skipped:
  Penny No. 200, read correctly, became 206 in the v7 test, whose extract
  jumps from No. 200 to No. 207.
- **Dates OCR can't read:** 12 of the 65 dated masthead-check pages have no
  date read (fused or garbled months, show-through text, OCTOBER in Cyrillic
  letters). In a full volume the running heads may still date the issue.
  Saturday No. 291's seal garbles its number, read as 17.
- **Month names match inside longer words** ("march" in "Marché"). With the
  masthead walk stopped at the top band [v7 7], no error from this is seen.
- **The Chambers 1840 volume is the American reprint** (numbered 105–107 on
  the dates of the Edinburgh Nos. 414–416, with different articles). Which
  edition the corpus uses is still to be decided with Owen. Its imprint
  ("NEW YORK: Printed and published by WILLIAM JACKSON…") is not in the
  Chambers imprint wording, so it is extracted as an article
  (`chambers_1840_0045`).
- **Mastheads of other forms** need a new pattern in
  `magazine_rules_config.py`. A volume printing its number or name in a
  way not listed will miss its issue starts, unless another mark finds them.

### 4.7 Not structured (low importance for the study)

- **Tables** are kept out of the text but not structured.
- **Subsections** are listed but not structured.
- **Editorial pieces without notice-style titles** stay `article`.

---

## 5. How well it does: held-out scores

Each version was scored once on issues not opened while it was built, against
a gold article list made from the printed pages. Scores on texts a version
was built from show only that its fixes worked. Each test used different
texts, so versions compare only roughly.

| Version | Held-out texts | Exact items | Boundary recall / precision | Titles | Issue numbers | Issue dates |
|---|---|---|---|---|---|---|
| v2 | Penny 1836, Saturday 1840, Chambers 1839 | 63/87 (72%) | 93% / 66% | 81% | 26% | – |
| v3 | Penny 1838, Saturday 1834, Chambers 1843 | 62/76 (82%) | 97% / 74% | 88% | 100% | 99% |
| v4 | Penny 1843, Saturday 1843, Chambers 1837 | 95/118 (81%) | 91% / 88% | 95% | 83% | 94% |
| v5 | Penny 1844, Saturday 1837, Chambers 1840 | 68/87 (78%) | 92% / 83% | 89% | 18% | 59% |
| v6 | none (issue metadata only) | – | – | – | – | – |
| v7 | Penny 1835, Saturday 1838, Chambers 1836 | 56/67 (84%) | 99% / 73% | 94% | 89% | 100% |
| **v8** | **Chambers 1844 (two issues)** | **20/21 (95%)** | **100% / 95%** | **90%** | **100%** | **100%** |

- **v8's test is one magazine, Chambers 1844, only.** v8 changed nothing for
  Penny, Saturday or the old Chambers (identical output, apart from one title
  in Chambers 1836 now right), so the v7 test stands as the latest
  three-magazine score.
- **v8's one split is a scorer artifact:** Chinese Puffing's last words also
  occur in the article before it (`v8_decisions.md`). The pipeline's article
  is right.
- **What the misses are:** splits at headings inside articles, and front or
  back matter left in the text (4.2, 4.4), which lose no text.

Sources:
- `evaluation/evaluating_v*_article_extraction/v*_gold_comp_eval_summary.md`;
- each version's "Held-out test" section;
- the v2 figures, from the corrected gold list (`v3_decisions.md`).

---

## 6. OCR evaluation

How good is the text inside the articles? The article scores in section 5
check *structure*: where each article starts and ends (by its first and last
words), titles, front and back matter, issue numbers and dates. They don't
read the text between an article's first and last words. The OCR evaluation
(December 2026) checks that text in two parts:

| Evaluation | Question | Scope |
|---|---|---|
| Gold article lists (section 5) | Is the text cut into the right articles, with the right fields? | held-out issues, hand-annotated |
| **Part A: accuracy** | Are the words read correctly? | 40 text boxes, blind transcription |
| **Part B: coverage** | Does every word Document AI read reach the output? | every page of all 20 v8 volumes, automatic |

### 6.1 Part A: accuracy

**Method.**
- **Sample:** 40 body-text boxes (30–300 words each), drawn at random with a
  fixed seed. There are 10 per layout (Penny, Saturday, Chambers 1832–1843,
  Chambers 1844 new series), spread over the held-out test volumes.
- **Gold:** Owen typed each box literally from its crop without seeing the
  OCR. Line-end hyphens are rejoined, small capitals typed as capitals, and
  italics typed as plain letters.
- **Gold corrections:** after a first scoring, 58 typing slips in the gold
  were confirmed against the printed crops and corrected.
- **Measures:** character and word error rates (CER, WER) = edits ÷ gold
  length, micro-averaged. "Normalised" means lowercased with punctuation
  removed: what word-based analysis such as topic modelling sees. It is the
  main figure. "Printed" keeps capitals and punctuation. Spacing around
  punctuation never counts as an error.
- **Two texts are scored:** `raw_ocr` is Document AI's own words inside the
  box, which measures the OCR. `pipeline_text` is the v8 region text, which
  is what the articles contain.

**Headline (normalised, 40 boxes, 5,548 words):**

| Text | CER | WER |
|---|---|---|
| Raw OCR | 0.39% | 0.67% |
| Raw OCR, without ocr_05 (a tilted page) | 0.18% | 0.43% |
| Pipeline text (in the articles) | 0.81% | 1.10% |

- **By layout (raw OCR, WER):** Chambers new series 0.25%, Chambers 0.40%,
  Saturday 0.77%, Penny 1.48%. Penny's figure comes almost entirely from
  ocr_05.
- **What the OCR errors are (56 token edits):**
  - words lost at the box edge on the tilted page (29%);
  - line-end hyphens mishandled;
  - dropped dashes and punctuation;
  - words read twice ("Santi, Santi");
  - misread characters ("Ist" for "1st", Cyrillic "в. с." for "B. C.");
  - a few words out of order.
- **What the pipeline adds (the gap between raw and pipeline text):**
  - words assigned to a neighbouring box on a tilted page (ocr_05);
  - a line from just outside the box joined in (ocr_22);
  - one broken word ("produc-. tive", ocr_21).

  In ocr_22, and for ocr_05's first line, the article text is still right.

### 6.2 Part B: coverage

**Method.** For every page, Document AI's words are matched, by count, to
the words in the pipeline's boxes (the regions CSV), grouped by where each
box goes. Words are the normalised words of Part A. A word the pipeline
joined across a line end is paired with the two halves Document AI read. The
scan's own stamp (HathiTrust lines and library marks, 16,671 words) isn't
printed text and is left out. No gold is needed, so the check can be rerun on
the full-run output.

**Headline (478 pages, 20 volumes, 813,687 words):**

| Where Document AI's words go | Share |
|---|---|
| In an article | **98.43%** (body text 96.62%) |
| Set aside by design (running heads, page numbers, mastheads, imprints, repeat-scan pages) | 1.45% |
| In no box | **0.12%** (1,012 words) |
| In the output but not read by Document AI on that page | 0.01% |

- **Of the 1,012 words in no box, 518 are body text** (0.06% of all words).
  They are nearly all single words or word halves at the start or end of a
  line. The rest are margin and rule noise, masthead lines and "VOL." marks.
- **The body-text losses cluster on a few pages.** Owen checked the five
  worst (Chambers 1843 pp. 9, 11, 29; Chambers 1840 pp. 10, 20): all are
  tilted or blurred scans, where box edges clip the start or end of lines.
  That is a limit of the scans, not of the rules.
- **Limit:** matching by count can't tell whether a word went into the
  *right* article on its page. The gold article lists cover that.

**Conclusion.** The words in the articles are read with under 1% word error,
and the articles carry everything Document AI read, to within about a tenth
of a percent. The losses that remain come from tilted or blurred scans.

### 6.3 Files

All in `evaluation/evaluating_ocr/`:

| File | What it is |
|---|---|
| `ocr_evaluation_guide.md` | **start here:** both parts, method, transcription rules, how to run |
| `ocr_summary.md` | Part A results: overall, by layout and year, error types, worst boxes |
| `ocr_coverage_summary.md` | Part B results: what it measures, headline, by layout and volume, lost lines to check |
| `score_ocr.py` | Part A scorer (self-tests with `--test`) |
| `ocr_coverage.py` | Part B coverage count |
| `make_ocr_sample.py` | draws the Part A sample and crops |
| `crops/`, `transcriptions/` | the 40 box crops and Owen's gold transcriptions |
| `gold_check_list.csv` | the 58 gold corrections, each confirmed against the crop |
| `ocr_error_categories.csv`, `ocr_word_errors.csv` | every Part A token difference and its error type |
| `ocr_coverage_lost_lines.csv` | every OCR line with words in no box, with its position on the page |

---

## 7. Code map: which files apply the rules

All in `pipeline/yolo_output_article_extraction/` unless noted. Pixel values
are at 300 DPI, and shares are of the page height unless said otherwise.

### `run_extraction.py`: the driver
- **Reads each page** (`read_page`), in order: `assign_docai_text` →
  `recover_unboxed` → `split_headings` → `split_footnote_tails` →
  `strip_junk_tails` → `split_heading_tails` → `clean_marks` → `drop_empty` →
  `promote_content` → `mark_rules` → `mark_masthead` (with the unboxed lines)
  → `mark_foot_issue` → `order_regions`, then `page_metadata`.
- **Then** (`extract`): `find_duplicates` → `issue_rhythm` → `segment` →
  `parse_index` / `check_index` → issue dates, numbers and
  `check_issue_numbers` → tables.
- **Leans on:**
  - the magazine's `issue_pages` for the rhythm (8, or 16 for Chambers 1844);
  - `CONFUSABLE` digit pairs (3/8, 6/8, 0/8, 1/7, 5/6, 0/9);
  - majority voting (`Counter`) over a run of consecutive issues in
    `infer_from_neighbours`;
  - `PIPELINE_VERSION` and `FROZEN_VERSIONS` for freezing;
  - `git_state` for `run_info.json`.

### `magazine_rules_config.py`: what differs between magazines
- **`MAGAZINES`:** per magazine, the column count, the issue length and four
  patterns:
  - **`columns`:** Penny, Saturday and `chambers_ns` 2; Chambers 3;
  - **`issue_pages`:** 8, or 16 for `chambers_ns` [v8 1];
  - **`name`:** the masthead name, e.g. `penny\s+magazine`;
    `edinburgh\s+j?ournal` (the J may be lost); Saturday's name split around
    its seal;
  - **`masthead_words`:** e.g. Chambers `conducted by|editors of|halfpence|printed by`;
  - **`imprint`:** the shared `_IMPRINT` (`LONDON:`, `PRINTED BY`,
    `PUBLISHED BY`, "publisher's agents", "Printer, 100") plus each
    publisher's name;
  - **`issue_number`:**
    - Penny `(\d{1,4})\s*\.\s*[\]3lI1]`, i.e. "270.]" with the bracket misread;
    - Saturday `(?:\bN[oº°]|№)\s*\.?\s*(\d{1,4})`;
    - Chambers and `chambers_ns` `(?:\bNUMBER|\bNo\.?)\s*(\d{1,4}|[IVXLCDM]{1,12})`,
      with the Roman numeral in capitals only.

  Also `editorial` (Saturday's SPCK committee) and `run_in_capitals_only`
  (both Chambers entries).
- **`VOLUMES`:** each volume's key, magazine, split, PDF, pages and index
  pages. Page ranges accept comma lists ("1-15,39,53-83").
- **`MODEL_OUTPUT_DIRS`:** where each split's YOLO and Document AI output
  lives.
- **Changes here** need a `check_verified.py` run afterwards.

### `layout.py`: boxes, columns, mastheads, reading order
| Rule | Function | Leans on |
|---|---|---|
| Overlapping duplicate boxes | `drop_overlaps` | `OVERLAP_DROP = 0.8` (share covered by higher-scoring boxes) |
| Roles from YOLO labels | `assign_roles` | `YOLO_ROLES` map |
| Columns, spanning boxes | `assign_columns`, `column_of` | the magazine's `columns`; `SPAN_SHARE = 0.2` of 2+ columns |
| Issue start, masthead extent | `mark_masthead`, `named_masthead` | regex `ISSUE_MARKS` (`published every`, `PRICE … ONE/TWO/THREE/A` in capitals, `No./№/number` + digit, `under the direction`, `society for the diffusion`), searched in boxes, picture boxes and unboxed lines [v8 1]; furniture boxes with the issue number and masthead words [v7 6]; `MASTHEAD_WORDS` (adds price, magazine, journal, supplement, month names, years 17xx–18xx); `MASTHEAD_ROW` (number, weekday date, price lines); thresholds `ISSUE_MARK_TOP = 0.35` (also where the walk stops [v7 7]), `MASTHEAD_MAX_WORDS = 40`, `NAME_MIN_PX = 70`, `MASTHEAD_FIGURE_TOP = 0.12`, `MASTHEAD_FIGURE_MAX_HEIGHT = 0.3`, `MIN_PARAGRAPH_PX = 120`, `MASTHEAD_ROW_WORDS = 12` |
| Issue number at the page foot | `mark_foot_issue` | regex `FOOT_ISSUE` `N[oº°]\.?\s*(\d{2,4})\.?\s*$`; `FOOT_ISSUE_BELOW = 0.85`; at most 3 words |
| Masthead lines in a picture | `picture_masthead_lines`, `picture_masthead_text` | the masthead regexes, line by line; read for the record, date and SUPPLEMENT [v7 1] |
| Masthead rows | `masthead_rows` | `ROW_TOLERANCE = 0.6` of a line height; `EMBLEM_LINE_HEIGHT = 1.8` (seal lettering left out) [v7 2] |
| Reading order | `order_regions` | bands cut at spanning boxes; columns left to right, top to bottom by box centre |

### `text.py`: words into boxes, recovery, cleaning
| Rule | Function | Leans on |
|---|---|---|
| Turned pages | `docai_tokens` | Document AI's page frame against the image's orientation; the direction putting more words in text boxes [v7 4] |
| Words to boxes | `assign_docai_text`, `contains` | word centre in box (`PAD_PX = 6`); `NEAR_PX = 30` above or below; `RULE_CHARS` ignored |
| Unboxed text recovered | `recover_unboxed`, `rejoin` | regex `WATERMARK` (`hdl.handle.net`, `google-digitized`, `public domain`, `digitized by`, `generated at`, `original from`, `GMT` times); line grouping at about 1.5 line heights; `STRIP_WORDS_PER_LINE = 1.5`, `STRIP_MAX_WIDTH = 0.15` of a column; `SIDE_GAP_PX = 30`; `REJOIN_MIN_LINES = 3`; `REJOIN_BELOW = 0.15` |
| Caption by a figure | `beside_figure` | `CAPTION_GAP_PX = 60`; the line within the figure's width; no caption box there |
| Heading split from a box's top | `split_headings`, `capitals_line` | `str.isupper()` with 2+ words; `HEADING_INSET = 0.08` each side (centred); `TABLE_DIGITS = 0.15` to skip tables |
| Footnote split from a box's foot | `split_footnote_tails` | regex `FOOTNOTE_LINE` `^\s*[*†‡•+]{1,2}\s*["'‘“]?[A-Z]`; `FOOTNOTE_TAIL_TYPE = 0.92`; at most `FOOTNOTE_TAIL_LINES = 8`; at least `FOOTNOTE_TAIL_ABOVE = 3` lines above |
| OCR noise lines dropped | `strip_junk_tails`, `noise_line`, `volume_vocabulary` | regex `JUNK_LINE` (opens with no capital, quote, bracket, dash or mark); digit-letter mix `\d[A-Za-z]\|[A-Za-z]\d`; non-Latin characters; a word count over the whole volume's OCR (`KNOWN_WORD_COUNT = 2`); at most 4 words a line, 3 lines |
| Heading split from a box's foot | `split_heading_tails`, `next_box` | capitals test; `HEADING_TAIL_CENTRED = 0.15` (left and right gaps); same printed line as the next box; `SENTENCE_END` on the line before |
| Printer's marks, OCR'd quotes | `clean_marks` | regexes `TRAILING_MARK` (signature or `VOL. I.` after a sentence end), `VOLUME_MARK`, `LEADING_MARK` (`0\d` before lowercase), `QUOTE_DIGITS` (`44`/`66` before a capital → “) |
| Empty boxes | `drop_empty` | no OCR words |
| Content YOLO set aside | `promote_content`, `type_size` | `CONTENT_MIN_WORDS = 12`; `CONTENT_TOP/BOTTOM = 0.08/0.95`; `SMALL_TYPE = 0.85` (median line height against the body's); not `FOOTNOTE`, imprint or watermark |
| Shared patterns | — | `SENTENCE_END` `[.!?:;"”’)\]]$`; `FOOTNOTE` `^\s*(?:[*†‡•+]\|§(?!\s*\d))`; `MARKED_TITLE` (a capitals title then `*†‡`) |
| Joining text | `join_lines`, `join_regions` | a line-end hyphen before lowercase is rejoined; a paragraph break between boxes unless the box above stops mid-sentence |

### `rules.py`: printed rules found in the image
| Rule | Function | Leans on |
|---|---|---|
| Finding rules | `find_rules`, `longest_run` | image analysis (Pillow and NumPy): ink is `DARK = 60` grey levels under the page median; run `MIN_LEN_PX = 60` to `MAX_SHARE = 0.6` of the width; `SOLID = 0.85` ink along it; `CLEAR_INK = 0.08` in the `CLEAR_PX = 6` rows above and below; gaps of `GAP_PX = 3` bridged; tilted detections grouped (`GROUP_PX = 30`, `GROUP_GAP_PX = 150`) |
| Centred in a column | `rule_column` | `CENTRED = 0.12` of the column width |
| Effect on boxes | `mark_rules`, `split_at`, `footnote_below` | not in figures; not in tables (`numeric`: `TABLE_SHARE = 0.3` of words with figures); `EDGE_PX = 20`; `FOOT_REACH_PX = 80` for set-aside boxes under a rule; the footnote test uses `FOOTNOTE` or a `*` in the first three words |

### `duplicates.py`: repeated scan pages
| Rule | Function | Leans on |
|---|---|---|
| Duplicate scans | `find_duplicates`, `set_aside` | word-set overlap: `SAME_TEXT = 0.6` with one of the `LOOK_BACK = 6` pages before |

### `articles.py`: articles, front and back matter, issue metadata
| Rule | Function | Leans on |
|---|---|---|
| The walk (3.6.2) | `segment` | the order of checks in 3.6.2; `close()` and `start()` |
| Issue date | `page_metadata`, `day_number`, `month_number` | regexes `DATE` (month name, day, optional ordinal, optional year 17xx–18xx), `ROW_DATE` (along a masthead row, up to three stray tokens) [v7 2], `MONTH_YEAR`; `MONTH` with abbreviations that need their full stop [v7 5]; days over 31 cut to their last digit by the printed ending [v7 3]; `HEAD_BAND = 0.08`; `PAGE_NO` for the printed page |
| Issue number | `issue_number`, `number_value` | the magazine's `issue_number`; `ISSUE_LABEL` (a line that is only a number, with "1.]" misreads); `ROMAN_LABEL` (2–12 Roman letters alone); `ROMAN` (a well-formed numeral); `ISSUE_NO` (shared `No./№/NUMBER/[` forms); years 1700–1899 rejected |
| SUPPLEMENT word | `says_supplement` | masthead, picture masthead lines and running head [v7 1] |
| Run-in heads | `run_in_head` | regex `RUN_IN_SEPARATOR` (stop, `?`, `!`, an optional mark, and/or 1–2 dashes, before a capital or quote); 2–8 words; `SMALL_WORDS`; `ABBREVIATIONS`; `DASHED_HEAD_SHARE = 0.5`; `RUN_IN_SPAN = 90` characters; fallback `CAPITALS_HEAD` (3–8 capitals words before a normal word) |
| New item from capitals or a rule | `new_item`, `ruled`, `item_break` | regex `CAPITALS_OPENING`; `SENTENCE_END`; `ITEM_GAP_PX = 20`; `rule_above`/`rule_below` from `rules.py` |
| After a colon | `segment` | regex `INTRODUCES` `:\s*[—–-]{0,2}\s*$` |
| YOLO title isn't a heading | `reads_as_heading` | `HEADING_SHARE = 0.6` of content words capitalised |
| Title inside an article | `inside_article` | a leading `(`; a leading quote in mixed case; a sum `\d[,.]?\d` (2 words or fewer); Chambers mixed case in a run; "No." removed before the case test |
| Headings with numbers | `segment`, `numbered_title` | regexes `TITLE_WITH_PART`, `NAMED_NUMBER_SUBJECT`, `NUMBERED_SUBJECT`; `CAPS_TITLE_MAX_WORDS = 15` |
| Sections | `segment`, `join_section_numbers` | regexes `SECTION_MARK` (`§ N. …`), `SECTION_NUMBER`, `SECTION_HEAD` (`SECTION/CHAPTER N.`); `SECTION_GAP_PX = 60` |
| Front matter | `segment`, `is_epigraph`, `centred_under_title`, `is_verse` | regexes `FRONT_TITLE` (`[`, a quote, `BY`, continued/concluded), `GENERIC_HEADING` (introduction, "second article/paper/part"), `GENRE_LABEL` ("A TALE.", "AN ENGLISH VILLAGE SKETCH.") [v8 2], `PART_LINE`, `BYLINE` (FROM/BY, `[From/Abridged/Extracted/Translated/Selected`), `BRACKETED`, `CONTINUATION_NOTE`, `SUBTITLE`, `FRONT_PREFIX`; `BYLINE_MAX_WORDS = 10`; `EPIGRAPH_MAX_WORDS = 130`; `CENTRED_MAX_WORDS = 14`, `CENTRED_INSET = 0.05`; `VERSE_FILL = 0.8` (average line fill) |
| Dash sign-offs | `attribution`, `title_case` | regexes `ATTRIBUTION` (sentence end, 1–3 characters of `SIGNOFF_DASH` `—–‒―−⸺⸻-`, then a capitalised phrase at the end) and `FROM_SOURCE`; `ATTRIBUTION_MAX_WORDS = 6`; `DASH_SOURCE_MAX_WORDS = 12`, `DASH_SOURCE_MAX_LOWER = 2`; `FROM_SOURCE_MAX_WORDS = 25`, `FROM_SOURCE_MIN_CAPS = 2`; `TITLE_SMALL_WORDS` |
| Sources without a dash | `no_dash_source`, `last_line_source`, `reads_as_source`, `close_back_matter` | regexes `ATTRIBUTION_NO_DASH` (2–8 words; hyphen pieces without `.` or `,`), `INITIALS`, `INITIALS_DATED`; `LAST_LINE_MAX_WORDS = 8`, `LAST_LINE_INDENT = 0.3`; `SOURCE_BOX_MAX_WORDS = 8` |
| "To be continued" | `segment`, `close_continued` | regexes `END_NOTE`, `CONTINUED_TAIL`; `TAIL_SOURCE_MAX_WORDS = 12` |
| Footnotes | `footnote_owner`, `attach_furniture_matter`, `lost_mark_footnote` | `FOOTNOTE`; the same mark searched up the column, then the page; `FOOTNOTE_MIN_WORDS = 8`, `FOOTNOTE_BELOW = 0.5`, `SMALL_TYPE` for set-aside boxes under a rule |
| Tables | `is_table` | YOLO `table`, or `numeric` with 8+ words and `PROSE_RUN` (three lowercase words in a row) at most 0.05 per word |
| Captions as titles | `caption_opens_article` | all capitals; not bracketed; not found by place (`unboxed_ocr`); the next box's case; `CAPTION_MAX_WORDS = 25` |
| Figures | `move_lone_figures`, `figure_title`, `heads_next` (in `segment`) | regexes `FIGURE_TITLE`, `FIGURE_TITLE_WHOLE`, `FIGURE_TITLE_BEFORE_CAPTION`, `FIGURE_TITLE_RUN`, `MASTHEAD_IN_FIGURE`, `MASTHEAD_MARK`, `FIGURE_HEADING`, `BRACKET_CAPTION` |
| Imprint, announcements | `segment` | the magazine's `imprint`; regex `ANNOUNCEMENT` (ready for delivery, price … pence/shilling, sewed, monthly parts, sold by, published this/on) in the first `ANNOUNCEMENT_CHARS = 150`; `IMPRINT_BELOW = 0.6` |
| Printer's signature, sign-off titles | `segment` | `SIGNATURE_MAX_WORDS = 3` below `SIGNATURE_BELOW = 0.88`; `OUTRO_MAX_WORDS = 12` |
| Supplements | `supplement_issue`, `supplement_section`, `supplement_front_sections` | regex `SUPPLEMENT_MARK` `\bsupplement\b` in the masthead or running head |
| Fragments rejoined | `rejoin_fragments` | `SENTENCE_END`; a trailing hyphen; `starts_lowercase`; `closed`; rule flags |
| Title tidying | `segment` | regex `TITLE_CONTINUATION` (`Continued.`/`Concluded.` at the end); a split at `[` |
| Article type | `segment` | regex `EDITORIAL` (`NOTICE(S)`, `ERRAT…`, `TO CORRESPONDENTS`, `NOTICE TO`); the magazine's `editorial` |

### `series.py`: series and continuations
| Rule | Function | Leans on |
|---|---|---|
| Leaders | `leader_of`, `figure_leader`, `caption_leader`, `assign_series_leaders`, `run_in_leaders`, `numbered_leader`, `caption_title` | regexes `FIGURE_LEADER` (2–6 capitals words), `NAMED_NUMBER`, `NO_NUMBER`, `LEADING_NUMBER` (I/V/X only, so "M. TURGOT." stays a name), `PART`; recurrence counted by issue on `key()` (content words in capitals, small words dropped); `RUN_IN_LEADER_WORDS = 2` |
| Part numbers | `read_parts`, `roman` | regexes `SERIES_NUMBER`, `PART`, `PART_DASH`, `ORDINAL_NOTE`, `PART_THE`; `ORDINALS` |
| Open / close language | `opens_part`, `closes_part` | regexes `OPENS` (continued/concluded in front matter), `OPENS_TEXT` ("in our first/last/former/previous/preceding number", first `OPENS_TEXT_CHARS = 300`), `CLOSES` (to be continued/concluded) |
| Linking parts | `link_continuations`, `link`, `base_title` | `key()` matches; `DISTINCTIVE_LEN = 6` for the shared-word fallback |
| Recurring titles | `series_of_recurring_titles` | the same title in 2+ issues, not linked |
| Display | `display`, `clean` | rejoins words broken across lines (`EXPERI- MENTAL`); title case |

### `volume_index.py`: the printed index as a check
| Rule | Function | Leans on |
|---|---|---|
| Parsing | `parse_index`, `column_lines`, `finish` | PyMuPDF text layer; three columns; margin from the median left edge; regexes `PAGE_NUMBER`, `ENDS_ON_PAGE`, `ILLUSTRATIONS` |
| Printed pages | `printed_pages` | fills unread page numbers by counting on from neighbours |
| Matching | `check_index`, `stems` | 5-letter stems (`STEM = 5`) of words of 4+ letters; a `GENERIC` stop list; title words count twice |
| Series from the index | `extend_series` | a group name that is a printed series name |

### `check_verified.py` (and `verified_pages.json`): regression check
- **What it does:** re-extracts the five hand-verified 1832 pages in memory
  and compares each page's articles in reading order.
- **Result:** exit code 1 on any change.

### Outside this folder
- **`pipeline/run_volume.py`:** runs a volume's page images, YOLO, Document
  AI and extraction, each in its own environment.
- **`pipeline/run_doclayoutyolo_batch.py`, `pipeline/run_docai_batch.py`:**
  the model runs.
- **Evaluation:**
  - `evaluation/evaluating_v2_article_extraction/score_gold.py` scores output
    against a gold list (`--version`, `--gold`, `--out`); its
    `VOLUME_ALIASES` maps gold volume names to pipeline keys, per gold list.
    The `evaluate_v*_with_gold.ipynb` notebooks show the results;
  - `build_texts/v7_masthead_check/score_mastheads.py` scores issue starts,
    numbers, dates and SUPPLEMENT page by page against the masthead sheet;
  - `evaluation/evaluating_v1_article_extraction/compare_versions.py` checks
    a version against the v1 reading-order log, and
    `make_reading_order_template.py` makes a box-by-box log for a
    page-by-page check;
  - `evaluation/evaluating_ocr/score_ocr.py` (OCR accuracy) and
    `evaluation/evaluating_ocr/ocr_coverage.py` (OCR coverage), section 6.
