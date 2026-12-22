# Rule Origins: the Pages and Articles Behind Each Rule

Most rules in the pipeline began with a particular article, page or printed
element that the version before it got wrong during gold-list testing. This
file lists those cases, version by version. The articles named here also show
many of the different forms an article in these magazines can take: epigraphs,
sign-offs, stacked headings, untitled fillers, poems, supplements, footnotes,
numbered parts and series.

The decision files (`v2_decisions.md`–`v8_decisions.md`) give each rule in
full, with its status and measured effect. This file gives only what prompted
each rule. The rule now in force is in `v8_rules_and_limits.md`.

**How to read the references:**
- **v2 page references** ("Penny p8 b11") are to the 1832 build volumes and
  the v1 reading-order log. "b" is the box number in the log.
- **"gold N"** is a row of the gold list the version was tested on:
  - v3 rules: the v2 gold list (Penny 1836, Saturday 1840, Chambers 1839);
  - v4 rules: the v3 gold list (Penny 1838, Saturday 1834, Chambers 1843);
  - v5 rules: the v4 gold list (Penny 1843, Saturday 1843, Chambers 1837).
- **"PDF p"** is the scanned page of the volume's PDF. A plain "p" in the
  decision files is usually the PDF page too.
- **Unclear:** where a decision file names no page or article, the row says
  so. Nothing here is filled in from memory.

The last section groups the same cases by article form.

---

## v2 (from the v1 reading-order log, 1832 volumes)

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| d1 Front and back matter by position | Penny p19 b9, p25 b2; Chambers p20 b26–27 (own box). Penny p6 b3, p25 b4/b8; Saturday p15 b8; Chambers p2 b4–5, p17 b2/b11, p19 b5 (boxed as a title). Saturday p10 b9; Chambers p11 b6, p4 b6 (merged into a paragraph). Penny p17; Saturday p14, p18, p22 (set aside: footnotes, "[To be continued.]") | About 50 of the 63 role errors. Sources and authors were labelled title, byline or note by kind of line. Owen flagged the Library of Entertaining Knowledge, Library of Useful Knowledge, Working Man's Companion and the Lady Jean note as extremely important | Everything between title and first paragraph is front matter; everything after the last paragraph is back matter, wherever YOLO put it |
| d1 Illustration above a title | "BRITISH ANIMALS." over the Mole | A figure moved to the wrong article | A figure moves to the next article only if it heads the page or carries its own heading |
| d2 Sign-offs with and without a dash | "Elliot's Letters from the North of Europe", "History of the Bible" (Chambers p8 b8, b17: OCR dropped the dash); "Tour of a German Prince." (Penny p26: no dash, no possessive); "Library of Entertaining Knowledge" (Chambers p13 b13) | Sources missed when OCR lost the dash or the source wasn't a possessive title | Dash + 2–8 title-case words ends the article; a short final phrase with no dash is recorded but doesn't end it |
| d3 Series and continuations | Series headings joined into titles: Penny p12 b1, p20 b4; Saturday p9 b1; Chambers p5 b13, p12 b6, p15 b1, p21 b10, p23 b1–2. "BIOGRAPHIC SKETCHES." / "DR. ALEXANDER MURRAY."; "THE WEEK"; Archery under "COLUMN FOR THE BOYS." (both series and continuation) | Leaders read as part of the title | A recurring leader over a second heading is the series; continuation wording links parts |
| d3 "To be continued" in a paragraph box | "American Musquitoes!" (Chambers p20 b24) | Merged into the article before | The phrase is back matter and ends the part |
| d3 known miss | The Swallow (Penny p12), under the Dormouse's "BRITISH ANIMALS." | No heading of its own | Later solved by the volume index (v3 d8a) |
| d4 Printed rules; volume index | Penny fillers: p8 (9 items run together, e.g. b11), p11 b8, p16 b8–10, p20 b2, p26 b5 and b8 (a ghost story 7 boxes long) | 16 of 22 merges were untitled Penny fillers | A printed rule between boxes starts a new item; the index flags pages with fewer items than entries |
| d4 Table under a rule | The bell-weights table (Saturday p21 b10) | A table became its own item | Kept separate with its intro (Owen; see d6) |
| d5 Run-in heads | "WHICH WAS THE GREATER FOOL?" (Saturday p23 b2); "Science preceding Art.—" (Penny p11), "The Secret of great Workers.—" (Penny p8); "VATICAN.—" (Chambers p22 b11); "NEGRO DOCTOR" with "—Edinburgh Cabinet Library" (Chambers p14 b22) | Heads ending "?", heads with lowercase words, and spaced dashes not found | Each extension rests on a printing convention (capitals for "?", dash for mixed case) |
| d5 Colon rule | TO A DAISY inside Poesie (Penny p15); "Under Seven", a table row (Penny p18) | A head after a colon split an article | After a paragraph ending in a colon, the next box continues the item |
| d5 known misses | "Instruction and Amusement" (Penny p8 b3), "Devotion of a great Mind…" (b5), "WHAT is true knowledge?" (Saturday p11 b8), VEGETABLES (Chambers p24 b4) | Need italics, or scrambled by tilt | Left |
| d6 Captions, figures, tables | Penny p9 b1, Saturday p4 b1 (caption inside a figure box); Saturday p21 b9 (a "caption" introducing a table); Saturday p12 b1 (picture before its title) | Captions lost or read as articles | Bracketed text in a figure is its caption; a caption ending in a colon is text; tables get the role `table` |
| d7 Imprint and notices | Saturday p16 b15–16, p24 b18–19 (Committee notices lost as imprint); p24 b20–23 (announcement, correctly imprint); p16 b14 (Erratum) | Everything after a title on the last page became imprint | Imprint matches publisher lines only; notices are articles (`editorial_notice`) |
| d8 Text recovery | "4585 tons." (Chambers p21 b8); junk and watermark boxes (Saturday p11 b1, p19 b2; Chambers p20 b17); tilt strips (Chambers pp. 7, 18, 20, 24); printer's marks ("VOL. I.", "3-2", "02") | Tilt strips, junk and the scan stamp became boxes | Strips rejoin their lines or are set aside; the stamp is never text |
| d9 Duplicate scan pages | Penny PDF pp. 22–23 repeat pp. 20–21 | The Library article ran through a copy of itself | A page sharing 60%+ of its words with a recent page is a duplicate |

## v3 (from the v2 gold list: Penny 1836, Saturday 1840, Chambers 1839)

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| d1 Printed rules mid-sentence | Living in Paris, `chambers_1839` PDF p7 → p8: "…by which young men" above a footnote rule; p8 "are bound together in London…" became article 4. Also "dustrious habits…", "grapher of Johnson…" | 16 of 19 rule-started extra articles began mid-sentence | A rule needs the box above to finish its sentence; a mid-sentence untitled article rejoins the one before |
| d2 Mastheads and issue numbers | `chambers_1839` PDF pp. 7, 15, 23: "NUMBER 414.", "SATURDAY, JANUARY 4, 1840.", "PRICE THREE HALFPENCE.", "PRINTED BY BRADBURY AND EVANS…" read as titles and articles. Penny 271 read as "10"; Penny 270, Saturday 484 not read | About 10 extra articles; Living in Paris split in four; Chambers numbers and dates 0% | Per-magazine number formats; the masthead band read across; neighbour inference |
| d3 Content YOLO calls furniture | Three untitled Saturday poems: gold 22 ("Blest Solitude!…"), 44 ("Oh, Charity!…"), 47 ("No radiant pearl…") | Lost as `abandon` boxes | A body-size `abandon` box of 12+ words inside the text area is content |
| d4 Captions as titles | "FLOATING TIMBER IN LOMBARDY" for The Timber-Floats of Germany and Italy (gold 30); "RUINS OF THE ABBEY OF ST. BERTIN…" for St. Omer's (gold 42). Mid-article "GOTHA.", "RICHMOND CASTLE". The v1 rule had been made for "THE MOLE." | A picture's caption replaced the real title | A capitals caption is a title only when no title follows |
| d5 Front matter between title and text | The Calendar (gold 21); Natural History of the Months (gold 27, Spenser epigraph); Quack Advertisements (Chambers gold 57); Nineveh epigraph (gold 33); "INTRODUCTION" for On Garden Herbs. I. (gold 48); "SECOND ARTICLE" for Speculation on Words (gold 87) and M. Turgot (gold 80); bracketed sources (Penny gold 5, 15) | Front matter split title from text, or was taken as the title | Generic headings, epigraphs, "By…" lines and subtitles are front matter and never start an article |
| d5 later additions | "(From Sharon Turner's…", "Second Article." (centred under a title); "THE HEIR OF THE ST GERANS."; "English Ingenuity and Enterprise in a New Point of View" | Unboxed capitals lines lost | Centred lines under a title are front matter; unboxed capitals lines are headings |
| d5 series after the run-in rule | "National Galleries… at Munich. The Glyptothek"; "A Discourse on Geology" | Series opened by a run-in head not found | A run-in opening recurring over different subjects is a series |
| d6 Sign-offs | Saturday gold 25 "Sterne.", 26 "Locke.", 36 "Brown", 38 "Crabbe.", 46 "Helvetius."; Chambers gold 62 "The Hand-Book to Paris.", 72 and 75 "Newspaper paragraph.", 73 "Dr Channing's Pamphlet on Self-Culture.", 74 "Hood's Comic Annual, 1830.", 77 "Waverly Novels, new edition.", 90 "Travels in North America…", 91 "Ayr paper."; Penny gold 2 "Dr F. Lieber…" | Sources left in the text | A dash is enough (no title-case test); a short capitalised phrase alone on the last line, set right, is a sign-off |
| d7 Footnotes | `chambers_1839` PDF p7 (both lower corners); Hibernation's "* Irritability is a term…" (p9); Chambers gold 52, 54, 65, 67, 84, 86 (wrong article); gold 87 "Nish is the word…" (p28, lost mark); "* Belzoni" boxed as a title (Penny gold 5) | Footnotes went to the page's last article | Attach by matching mark up the column, then the page, then position |
| d8a Index groups | The Swallow; "Remarkable Cases of Circumstantial Evidence" (Chambers gold 81–85); *Old English Ballads*, *Romantic Ballads*; *Poetry* (a compiler's category) | One heading over several pieces | The index extends a printed series heading (`extend_series`); `index_group` records the rest |
| d8b Numbered titles | "On Garden Herbs. I." and "II."; Saturday gold 31, 42, 43, 48; Penny 14; Chambers 87 (flagged "extra series"); M. Turgot (Chambers gold 69, 80: series and continuation) | Numbered titles made false series | A number is a part of a continuation; a number on the leader is the series' numbering |
| d9 Known limits | Section breaks under a rule (On Garden Herbs; 2 Chambers cases); "THE TOWER OF LONDON.—No. I." (Penny gold 17); prose epigraphs (Saturday gold 27, 33, 48; Chambers 57) | | Noted |
| d10 Headings inside an article | Fugitive Writings of James Boswell (Chambers gold 53, a quoted play split in four); "L.466,089" (gold 54); Grave Literature (gold 71, a quoted inscription); "(Charge to the Jury.)" | Headings in quoted or tabular matter started articles | After a colon, in quotes or brackets, or mostly figures: stays in the article |
| d11 Figure boxes | Saturday: 3 extra articles opened by figures; "THE SATURDAY MAGAZINE. 1840.]" inside a figure; "ST. OMER'S, IN FRANCE. I.", "THE GIRAFFES AT THE ZOOLOGICAL GARDENS" | A figure opened an article by itself | A figure joins the next titled article or the one being read |
| Refinements in the 1832 check | Chambers 1832 p16 (OCR lowercase under a real rule); p20 (article closed by a sign-off); "BRITISH ANIMALS." / "THE DORMOUSE." | Fixes over-reached | A real rule still starts an item; a closed article takes no fragment; under a recurring leader the caption is the title |

**Held-out findings carried to v4:** `heading_signal_check.py` (a printed
line above a heading: 53 real, 0 false); Chambers 1843 p9 is a distorted scan
and shouldn't drive rules.

## v4 (from the v3 gold list: Penny 1838, Saturday 1834, Chambers 1843)

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| 1 Supplement mastheads, pictures, month dates | `penny_1838` PDF p18, No. 433 (supplement masthead read as an article); `penny_1838` PDF p14, No. 432 (title "PUBLISHED EVERY SATURDAY", should be Laborde); `saturday_1834` PDF p5, No. 138 ("HEREFORD CATHEDRAL", a 0-word article); `saturday_1834` No. 139 (no date). In the check: "INFANT ACADEMY; AFTER SIR JOSHUA REYNOLDS" (`saturday_1840` PDF p6) | Front-page pictures and supplement mastheads misread | "Supplement" is masthead wording; a caption beside a figure stays a caption; month-only dates |
| 2 Supplements | Penny No. 272 "The Tower of London"; Penny No. 433 "Public Improvements" (3 pieces); Saturday No. 139 "Sketches of the Highlands" (Iona, Staffa, Mull, Arisaig, Small Isles) | A supplement broke into several articles | A supplement is one article; its headings are subsections |
| 3 Numbered headings | English Romantic Ballads No. V (`penny_1838` PDF p6); Public Improvements No. II (PDF p18); Mines of Great Britain No. III (`saturday_1834` PDF p8); On Wills No. IV (PDF p10); Sketches… Part the Second (PDF p14); Familiar Illustrations of Experimental Science No. IV (PDF p27, "EXPERI- MENTAL") | The series name was taken as the title | "No. N." with its own subject is a series part; "PART THE SECOND." is front matter |
| 4 Footnote and section marks | "•" and "+" footnotes: `penny_1836` p27, `penny_1838` p11, `saturday_1834` p6, p8, p22. "§ 7." in On Wills (`saturday_1834` PDF p10) | "§" read as a footnote split On Wills | "•" and "+" are marks; "§ N." is a section heading |
| 5 Footnotes inside a text box | `chambers_1843` p11, p29; Penny 1832 p19; `penny_1838` p14, p16; `saturday_1840` p19 ("* Nahum, ch. i. v. 8."). In the check: "* AIR, Ally Croaker." (`chambers_1839`, a play cue) | Footnotes boxed with the paragraph above | A marked, smaller-type tail of 3+ lines below is cut as back matter |
| 5 tried and dropped | Two poems in `saturday_1840`; the notice on `chambers_1839` p30 | Unmarked-footnote rule took real text | Removed; misses accepted (`penny_1836` p23 Hentzner; `penny_1838` p12, p19; `saturday_1834` p14) |
| 6 Chambers sign-off dashes | "---Scottish Jests and Anecdotes.", "---Bentley's Miscellany." (`chambers_1843`); "Dr Channing's Pamphlet on Self-Culture." (`chambers_1839`). In the check: "Elliot's Letters…", "Cobbett's Cottage Economy" (1832 Chambers) | OCR dash forms and hyphenated words not accepted | 1–3 dash characters or look-alikes; hyphens allowed but no "." or "," inside |

**Left on the v3 test texts:** "Rural and Domestic Life / In Germany",
"The Forbidden Fruit / or, Eve's Apple Tree of Ceylon" (titles over two
lines); Agriculture in England / The Walhalla (Chambers 1843 gold 34–35,
merged); "Tact." (gold 1, on the distorted p9).

## v5 (from the v4 gold list: Penny 1843, Saturday 1843, Chambers 1837)

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| A Heading on a box's last line | "FROGS.", "GENERAL" / "STATE OF STATISTICS.", "SINGULAR HARE" / "HUNT." (Chambers 1837 p15); "INSURANCE OF SHIPPING.—"LLOYD'S LIST."" (Penny 1843 p20) | The next item's heading boxed with the paragraph above | A centred capitals last line after a finished sentence becomes a heading |
| B OCR noise at a box's end | "19VO" (Saturday 1843 p19); "enterol el / ed. ૧૦ / ant oini odord" (p15); Heracleitus (gold 42) | Noise hid a finished sentence, so the next piece merged | Up to three short noise lines dropped |
| C Penny foot numbers | Penny 1843 p6, p14, p22 (Nos. 691–693); dates split "[JANUARY 14," / "1843.]" | No masthead from 1841; numbers 0/18 | "No. N." at a page foot starts an issue; the year comes from running heads |
| D Caption under a figure | "COLOSSAL STATUE DRAWN TO ITS PLACE." (Saturday 1843 p7); Epictetus quote (gold 22). Penny 1832 p4 "[Horns of the Wapiti.]" kept the line-under-caption rule | A caption became a false article's title | An unboxed capitals line at a figure is its caption |
| E Title with a footnote mark | "MANAGEMENT AND MISMANAGEMENT.*" (Chambers 1837 p30) | Article taken as a footnote and lost | A capitals title with a mark is a title |
| F Numbered sections | A Brief History of the Fine Arts VIII, "The History of Copper-Plate Engraving.—Concluded", "SECTION 1. EARLY BRITISH ENGRAVING" (Saturday 1843 PDF p21–28, gold 47) | Section read as the title, title as the series | "SECTION N." is a section; a numbered caption before the title is the series leader |
| G Longer "From…" sources | "—From a forthcoming work by Dr Busham of Dumfries…" (Chambers 1837 gold 81) | Over the 12-word limit | "—From" sources up to 25 words |
| H Roman issue numbers | Owen's description of the v5 test set's Chambers mastheads ("No. CCLXXIV.") | Written before the test texts were opened | Roman numerals after "No." or "NUMBER" |
| Settled from Owen's item notes | "On Dioramic Painting. II. Portable Diorama" (continuation); "Public Improvements.—No. II., Provincial Towns." (series) | | Series vs continuation stays as built |

**Known misses:** "PARODY ON…" (Chambers 1837 p31); Penny's italic run-in
"Pekin."; "this world of an east side boota" (Saturday 1843 p11); "From
Observations on the Preservation of Hearing…" (Chambers 88); section heads
"ENGLISH AND FRENCH.", "5. DRESSING FOR COMPANY.", "FRANCE. BERANGER."
(Chambers 1837).

## v6 (from the v5 held-out volumes: Saturday 1837, Penny 1844, Chambers 1840)

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| 1 Picture boxes over the masthead | Saturday 1837 Nos. 291–293 (picture boxes of 52 and 61 words; "SPRICE enco … ONE PENNY", "N№ 293.") | Over the 40-word masthead limit | A top picture box with masthead wording marks an issue start at any length |
| 2 Magazine name in a tall picture | "THE PENNY MAGAZINE." running head in a picture box (Penny 1844 p9) | A false issue start numbered "4" | The name counts only in a masthead-sized box |
| 3 Bare Roman numeral | "CV.", "CVII." (Chambers 1840) | Numbers not read | A numeral of 2+ letters alone in the masthead is the number |
| 4 "EDINBURGH OURNAL" | Chambers 1840 p24 | J lost by OCR | Accepted as the masthead name |
| 5 8-page rhythm | Saturday 1837 p5, 13, 21; Penny 1838's supplement 4 pages after its issue | (Owen's convention; a safety net) | Drop or fill starts on the 8-page rhythm |
| 6 "No." in a capitals heading | "'ESSAYS ON THE LIVES OF REMARKABLE PAINTERS.—No. XX.*" (Penny 1844 p9) | Read as a quotation inside an article | "No." doesn't make a heading mixed case |
| 7 Masthead record in a picture | Saturday masthead change, 21 January 1837 (Nos. 291 vs 292–293) | Masthead lines in pictures not recorded | `masthead_text` keeps them |

## v7 (from the 84-page masthead check)

The rules were written from `build_texts/v7_masthead_check/masthead_check_sheet.csv`.
The decision file names only some of the pages.

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| 1 Masthead lines in a picture read for date | Saturday "502.]" form; pages not named | Dates and SUPPLEMENT missed | Picture-box masthead lines read for both |
| 2 Dates along the masthead row | Saturday "Nº 290. JANUARY [seal] 7TH, 1837."; Penny "April 30 to May 31" (the guard) | OCR read the row out of order | Masthead lines rebuilt into printed rows |
| 3 Seal digits | "69TH" for 9TH, "66TH" for 6TH | Seal rim added a digit | Two-digit day read by its last digit when the ending fits |
| 4 Turned pages | Saturday 1840 p6 (sideways engraving chose the wrong turn); four turned pages | Words placed a quarter turn off | Words turned back, direction by YOLO text boxes |
| 5 Abbreviated months, ", to" ranges | Penny Nos. 438, 502, 792; "December 31, 1838, to January 31, 1839" | Months and ranges not read | "AUG.", "SEPT." with a full stop count |
| 6 Masthead boxed as furniture | Saturday Nos. 739 and 791 (1844) | Masthead never read | A top furniture box with number and masthead words is the masthead |
| 7 Masthead walk stops | Penny No. 306: "[Marché des Innocens, Paris.]" and "… the next Supplement" | Caption and note taken as masthead | Walk stops at 35% of the page |
| 8 Tilted masthead rows | Saturday No. 345: "N° 345. NOVEMBER" / "18TH, 1837." | A row broken across two | Neighbouring rows read together |

**Held-out findings (not fixed):** Turkish Improvements and Kay's Portraits
and Caricatures (Chambers 1836, split at section heads); Nares's Glossary
(Penny 1835, split at headwords "Black Monday", "Childermas Day"); Caister
Castle, Norfolk (Saturday 1838, merged); Penny No. 200 read as 206.

## v8 (from the Chambers 1844 build issue, No. 23)

| Rule | Prompted by | What went wrong | What the rule does |
|---|---|---|---|
| 1 Masthead marks in unboxed lines; 16-page issues | "No. 23. NEW SERIES." (no box); ribbon read "CHAMBERS JOURNAL EDINBURGH"; a false start at p. 361 splitting "Help Yourself" | Masthead not found; then the 8-page rhythm put a false issue mid-issue | Masthead wording in unboxed top lines starts an issue; issue length set per magazine |
| 2 Genre label under a title | "HELP YOURSELF." / "A TALE."; also fixed "THE STRANGE FISH" / "AN ENGLISH VILLAGE SKETCH." (Chambers 1836, gold row 18) | The label taken as the title, the title as a series | "A/AN + up to two words + form noun" alone is front matter |

**Left:** Jean de Nivelle, split at the song's heading "JEAN DE NIVELLE."
under "No. IV. JEAN DE NIVELLE."; its epigraph; London Chit-Chat's "May,
1844." dateline. **Held-out:** The Bridge of Sighs (epigraph "'Drowned!
Drowned!'—Hamlet." read as text); "RECOLLECTIONS OF AN ITALIAN." / "ARREST
OF THE ABBÉ BARTHÉLEMY.*" (stacked headings, leader or title?).

**Beau Brummell (held-out gold 4): a gold error, not a pipeline error.** The
footnote naming the book under review carries its mark on the title. The gold
first put it in front matter; the pipeline put it in back matter. Owen
(2026-12-22): footnotes are always back matter, so the gold was corrected and
the test rescored (front matter 2/4, back matter 15/15).

---

## The same cases by article form

A starting point for the article forms taxonomy (`../../article_forms_taxonomy_plan.md`).

| Form | Articles and elements that shaped the rules |
|---|---|
| Title + epigraph | Natural History of the Months (Spenser); Nineveh; the Lady Jean ballad; Jean de Nivelle; The Bridge of Sighs ("—Hamlet.") |
| Title + byline, source or subtitle (front matter) | "AN ENGLISH TALE, BY MISS MITFORD."; "(From Sharon Turner's…"; "[From a Correspondent.]"; bracketed sources (Penny 1836 gold 5, 15) |
| Title + genre label | "HELP YOURSELF." / "A TALE."; "THE STRANGE FISH" / "AN ENGLISH VILLAGE SKETCH." |
| Title + generic heading | "INTRODUCTION" (On Garden Herbs. I.); "SECOND ARTICLE" (Speculation on Words, M. Turgot, Facts about the Chinese) |
| Body + sign-off (back matter) | "Sterne.", "Locke.", "Crabbe."; "—Bentley's Miscellany."; "Newspaper paragraph."; "—From a forthcoming work by Dr Busham…" |
| Source by title footnote (one source for the whole article, back matter) | Beau Brummell (Chambers 1844: "* The Life of George Brummell, Esq.… By Captain Jesse…", the book under review); "MANAGEMENT AND MISMANAGEMENT.*" ("* Education Reform, by Thomas Wyse…") |
| Body + footnotes | Living in Paris (both corners of `chambers_1839` p7); Hibernation; "* Nahum, ch. i. v. 8."; "MANAGEMENT AND MISMANAGEMENT.*" |
| Untitled filler | Penny 1832 p8 (nine items); the ghost story (Penny 1832 p26); Epictetus quote (Saturday 1843) |
| Run-in head, no title box | "WHICH WAS THE GREATER FOOL?"; "Science preceding Art.—"; "VATICAN.—"; "NEGRO DOCTOR" |
| Untitled poem | "Blest Solitude!…", "Oh, Charity!…", "No radiant pearl…" (Saturday 1840) |
| Series leader + title | "BIOGRAPHIC SKETCHES." / "DR. ALEXANDER MURRAY."; "BRITISH ANIMALS." / "THE DORMOUSE."; "COLUMN FOR THE BOYS." / Archery |
| Series with a number | English Romantic Ballads No. V; Public Improvements No. II; On Wills No. IV; "ESSAYS ON THE LIVES OF REMARKABLE PAINTERS.—No. XX." |
| Continuation in parts | On Garden Herbs I, II; Emigration (Chambers 1832, issues 1→3); Sketches… Part the Second; On Dioramic Painting. II |
| Picture before the title | "FLOATING TIMBER IN LOMBARDY"; "RUINS OF THE ABBEY OF ST. BERTIN…"; "THE MOLE."; "COLOSSAL STATUE DRAWN TO ITS PLACE." |
| Supplement (one long article with sections) | Sketches of the Highlands (Iona…); The Tower of London; Public Improvements; A Brief History of the Fine Arts VIII (sections 1–10) |
| Quoted matter inside an article | Fugitive Writings of James Boswell (a play); Grave Literature (an inscription); "L.466,089" |
| Editorial notice | The Committee of General Literature and Education's notices; Saturday's Erratum |
| Table | Saturday bells, bread, mortality; Penny religions, passage prices; Chambers libraries |
