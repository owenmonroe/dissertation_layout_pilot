# OCR coverage: where every Document AI word ends up (v8)

Part B of the OCR evaluation (see `ocr_evaluation_guide.md`). Written by `ocr_coverage.py`.

## What this measures

Part A asked whether Document AI reads the words correctly. Part B asks whether every word it read reaches the pipeline's output, and where. It needs no gold, so it covers every page of all 20 frozen v8 volumes.

The gold article evaluations (`evaluation/evaluating_v8_article_extraction/` and earlier) check article *structure*: where each article starts and ends (by its first and last words), titles, front/back matter, issue numbers and dates. They do not look at the text between an article's first and last words, so a box or line lost mid-article would not show there. Part B checks exactly that: the *completeness* of the text. Together: Part A = words read correctly, gold evaluation = text put in the right articles, Part B = no text lost on the way.

## Headline

- 98.43% of Document AI's words are in an article (96.62% in body text).
- 1.45% are set aside by design: running heads, page numbers, mastheads, imprints, and repeat-scan pages.
- 0.12% (1,012 words) are in no box. Of these, 518 words (0.06% of all words) are body text, nearly all single words or word halves at the start or end of a line, concentrated on a few pages (the 10 worst hold 183 of them). Owen checked the five worst on the page images (2026-12-22): all are tilted or blurred scans, where box edges clip the start or end of lines (as in Part A's ocr_05), a limit of the scans rather than of the pipeline's rules. The rest are OCR noise from margins and rules, masthead lines, and printer's marks.
- 0.01% of words in the output were not read by Document AI on that page (made or altered by the pipeline).

So the text the articles carry is, to within about a tenth of a percent, everything Document AI read on the printed pages.

## How it works and its limits

- Words are matched per page by count (lowercase, punctuation removed; Part A's normalised words). A word the pipeline joined across a line end is paired with the two halves Document AI read. The scan's own stamp (HathiTrust and library lines) is not printed text and is left out.
- Matching by count cannot tell whether a word went into the *right* article on its page (Part A's ocr_05: line-start words put in a neighbouring paragraph still count as body text). That is what the gold evaluations' boundary checks cover.
- For a common word ("the", "his") missing on a page, the line it is pinned to in `ocr_coverage_lost_lines.csv` is a guess; the page and the word are right.
- Kinds of lost line are set by rule: OCR noise (the pipeline's own noise test, or no word known in the volume); head of page (top 8%, or masthead capitals on an issue's first page down to 25%); foot of page (bottom 7%); printer's mark (VOL. ...); otherwise body of page.

478 pages in 20 volumes, 813,687 Document AI words (normalised: lowercase, punctuation removed; a word cut at a line end counts as two).

## Overall
| destination | words | share |
|---|---|---|
| article: body text | 786,217 | 96.62% |
| article: front/back matter | 9,023 | 1.11% |
| article: title | 2,140 | 0.26% |
| article: caption / words in picture | 2,129 | 0.26% |
| article: table | 1,408 | 0.17% |
| page furniture (by design) | 9,256 | 1.14% |
| repeat scan (by design) | 2,502 | 0.31% |
| dropped box | 0 | 0.00% |
| in no box | 1,012 | 0.12% |
| **total** | **813,687** | 100% |
| changed by the pipeline (words in boxes not read by Document AI on that page) | 80 | 0.01% |
| scan stamp (not printed; left out) | 16,671 | |

## By layout
| layout | OCR words | in an article | furniture | repeat scan | dropped box | in no box | changed |
|---|---|---|---|---|---|---|---|
| chambers | 415,726 | 99.11% | 0.76% | 0.00% | 0.00% | 0.13% | 0.01% |
| chambers_ns | 69,265 | 98.53% | 1.42% | 0.00% | 0.00% | 0.05% | 0.00% |
| penny | 161,908 | 96.86% | 1.48% | 1.55% | 0.00% | 0.12% | 0.01% |
| saturday | 166,788 | 98.23% | 1.64% | 0.00% | 0.00% | 0.13% | 0.03% |

## Build vs held-out test volumes
| split | OCR words | in an article | furniture | repeat scan | dropped box | in no box | changed |
|---|---|---|---|---|---|---|---|
| build | 155,130 | 96.79% | 1.51% | 1.61% | 0.00% | 0.09% | 0.00% |
| test | 658,557 | 98.82% | 1.05% | 0.00% | 0.00% | 0.13% | 0.01% |

## By volume
| volume | OCR words | in an article | furniture | repeat scan | dropped box | in no box | changed |
|---|---|---|---|---|---|---|---|
| chambers | 71,961 | 99.06% | 0.84% | 0.00% | 0.00% | 0.10% | 0.01% |
| chambers_1836 | 67,223 | 99.06% | 0.92% | 0.00% | 0.00% | 0.02% | 0.00% |
| chambers_1837 | 73,634 | 99.28% | 0.64% | 0.00% | 0.00% | 0.08% | 0.00% |
| chambers_1839 | 66,753 | 99.08% | 0.79% | 0.00% | 0.00% | 0.12% | 0.00% |
| chambers_1840 | 68,626 | 99.18% | 0.67% | 0.00% | 0.00% | 0.15% | 0.01% |
| chambers_1843 | 67,529 | 98.96% | 0.69% | 0.00% | 0.00% | 0.35% | 0.01% |
| chambers_1844 | 22,872 | 98.46% | 1.48% | 0.00% | 0.00% | 0.06% | 0.00% |
| chambers_1844_test | 46,393 | 98.57% | 1.39% | 0.00% | 0.00% | 0.04% | 0.00% |
| penny | 33,625 | 90.96% | 1.55% | 7.44% | 0.00% | 0.05% | 0.00% |
| penny_1835 | 26,691 | 98.34% | 1.58% | 0.00% | 0.00% | 0.08% | 0.00% |
| penny_1836 | 26,252 | 98.21% | 1.66% | 0.00% | 0.00% | 0.13% | 0.00% |
| penny_1838 | 19,565 | 97.85% | 2.02% | 0.00% | 0.00% | 0.12% | 0.01% |
| penny_1843 | 28,275 | 98.76% | 1.00% | 0.00% | 0.00% | 0.24% | 0.01% |
| penny_1844 | 27,500 | 98.67% | 1.23% | 0.00% | 0.00% | 0.10% | 0.01% |
| saturday | 26,672 | 96.60% | 3.27% | 0.00% | 0.00% | 0.13% | 0.00% |
| saturday_1834 | 25,690 | 98.60% | 1.29% | 0.00% | 0.00% | 0.11% | 0.00% |
| saturday_1837 | 27,256 | 98.68% | 1.21% | 0.00% | 0.00% | 0.11% | 0.00% |
| saturday_1838 | 29,923 | 98.58% | 1.29% | 0.00% | 0.00% | 0.13% | 0.00% |
| saturday_1840 | 26,946 | 98.36% | 1.51% | 0.00% | 0.00% | 0.13% | 0.00% |
| saturday_1843 | 30,301 | 98.48% | 1.33% | 0.00% | 0.00% | 0.19% | 0.16% |

## What the words in no box are
Each Document AI line with words in no box, by kind (head band = top 8% of the page, foot band = bottom 7%).

| kind | lines | words in no box | share of all OCR words |
|---|---|---|---|
| OCR noise | 213 | 260 | 0.03% |
| body of page | 493 | 518 | 0.06% |
| foot of page (imprint, signature) | 11 | 26 | 0.00% |
| head of page (masthead, running head) | 122 | 183 | 0.02% |
| printer's mark (VOL. ...) | 14 | 25 | 0.00% |

## Pages losing the most body text

| volume | page | body words in no box |
|---|---|---|
| chambers_1843 | 11 | 30 |
| chambers_1843 | 9 | 22 |
| chambers_1840 | 10 | 21 |
| chambers_1840 | 20 | 20 |
| chambers_1843 | 29 | 18 |
| chambers_1840 | 14 | 16 |
| penny_1843 | 20 | 15 |
| chambers_1843 | 7 | 15 |
| chambers_1840 | 26 | 14 |
| chambers_1839 | 12 | 12 |

## Largest body-of-page lines in no box (to check on the page image)

| volume | page | lost words | y | x | line |
|---|---|---|---|---|---|
| penny_1843 | 28 | 3 of 11 | 0.141 | 0.334 | sea-faring men upon any of his majesty's coasts what- |
| chambers_1839 | 12 | 2 of 8 | 0.1 | 0.265 | through his common school course with the rapidity |
| saturday_1838 | 9 | 2 of 3 | 0.158 | 0.112 | a bas 61 |
| chambers_1837 | 18 | 2 of 10 | 0.101 | 0.219 | ing-bird thus concludes: "Both in his native and do- |
| chambers_1843 | 13 | 2 of 11 | 0.088 | 0.55 | she eyed Marion sourly, as if she suspected her of in- |
| chambers_1843 | 9 | 2 of 8 | 0.204 | 0.249 | the cheapness of a university education, generally re- |
| chambers_1843 | 9 | 2 of 7 | 0.111 | 0.247 | household and social accomplishments are made the |
| chambers_1843 | 9 | 2 of 4 | 0.096 | 0.17 | ing and writing are. |
| chambers_1840 | 10 | 2 of 12 | 0.101 | 0.244 | best-travelling by night or by day, or in rain or sun- |
| chambers_1840 | 26 | 2 of 10 | 0.113 | 0.511 | pale, and he took scarce any food. It was evident |
| chambers_1840 | 26 | 2 of 10 | 0.097 | 0.511 | fixed-like in his expression, and so mournful in his |
| penny_1843 | 14 | 2 of 3 | 0.892 | 0.795 | VOL. XII.-C |
| penny_1843 | 18 | 2 of 3 | 0.08 | 0.53 | THE PENNY MAGAZINE. |
| penny_1843 | 18 | 2 of 19 | 0.104 | 0.549 | The princess Elizabeth, as is generally known, passed | from the Tower to pass through the |
| chambers_1840 | 20 | 2 of 10 | 0.105 | 0.236 | This conduct is infamous, for you are a good workman, |
| chambers_1840 | 20 | 2 of 11 | 0.095 | 0.236 | are at the point of starvation; they have neither food nor |
| penny_1843 | 28 | 2 of 8 | 0.173 | 0.332 | perishing through their negligence or want of care." |
| chambers_1840 | 10 | 2 of 10 | 0.11 | 0.244 | shine?" This recalled me to a sense of the rapidity |
| chambers_1843 | 20 | 2 of 4 | 0.93 | 0.393 | Te talet eve ta |
| chambers | 20 | 2 of 11 | 0.164 | 0.233 | when all on a sudden the good landlord advanced from the |
| chambers | 18 | 2 of 11 | 0.089 | 0.213 | him the manor of Carnwath, in Clydesdale, in reward for his |
| saturday_1843 | 8 | 2 of 2 | 0.107 | 0.67 | Fig. 1. |
| saturday_1843 | 19 | 2 of 2 | 0.745 | 0.111 | ent mot |
| saturday_1843 | 18 | 2 of 9 | 0.347 | 0.293 | 3. The galleries. 4. The chambers. eft i ente |
| penny_1836 | 12 | 1 of 10 | 0.453 | 0.281 | tivation of the vine is the most advanced, and the |

## Largest lines in no box (all kinds)
All of them are in `ocr_coverage_lost_lines.csv` (x/y = centre of the line as a share of the page).

| volume | page | lost words | y | x | line |
|---|---|---|---|---|---|
| saturday_1834 | 28 | 9 | 0.937 | 0.536 | LONDON Published by JOHN WILLIAM PARKER, WEST STRAND; and sold by all Booksellers. |
| saturday_1837 | 13 | 9 | 0.06 | 0.241 | spes edt 30 al godeid a lo tedt godeidsko |
| saturday_1840 | 19 | 7 | 0.946 | 0.221 | 20.05 U 20.05 U 20 |
| chambers_1843 | 18 | 6 | 0.962 | 0.475 | ΤΟ ΟΙΟ ΟΙΙΙΟ 010 ΟΙΙΙΟ ΟΙΟ |
| chambers_1843 | 13 | 6 | 0.073 | 0.831 | win of Kent, in 1066, and the same year William I., the |
| chambers_1843 | 10 | 6 | 0.964 | 0.399 | v grg vay gra yay gry |
| chambers_1839 | 12 | 5 | 0.07 | 0.267 | the present time a public character in the city of Edinburgh |
| chambers_1843 | 10 | 5 | 0.956 | 0.399 | 4 818 Δυλ εις Κυλ διδ |
| penny | 1 | 5 | 0.1 | 0.537 | Society for the Diffusion of Useful Knowledge. |
| chambers_1844_test | 23 | 4 | 0.226 | 0.201 | No. 25. NEW SERIES. |
| chambers_1844 | 7 | 4 | 0.22 | 0.182 | No. 23. NEW SERIES. |
| chambers_1839 | 17 | 4 | 0.048 | 0.494 | CHAMBERS'S EDINBURGH JOURNAL. |
| saturday_1838 | 21 | 4 | 0.07 | 0.52 | OUT KNOWLEDGE IT IST |
| chambers_1839 | 12 | 4 | 0.039 | 0.548 | CHAMBERS'S EDINBURGH JOURNAL. |
| saturday_1834 | 28 | 3 | 0.061 | 0.535 | another by radiation and by conduction. Radiation | and among whose particles it is transm |
| chambers_1843 | 7 | 3 | 0.174 | 0.454 | CONDUCTED BY WILLIAM AND ROBERT CHAMBERS, EDITORS OF "CHAMBERS'S INFORMATION FOR THE PEOPL |
| saturday_1837 | 13 | 3 | 0.099 | 0.435 | ds sountRATURE AND EDUCATION |
| penny_1843 | 28 | 3 | 0.141 | 0.334 | sea-faring men upon any of his majesty's coasts what- |
| chambers_1839 | 12 | 3 | 0.062 | 0.267 | , though it is many years ago. There is at |
| saturday_1843 | 7 | 3 | 0.885 | 0.102 | sw euista o |
| chambers_1840 | 10 | 3 | 0.078 | 0.379 | told me many such tales, had not my little busy com- | There's another flash o' lightning! |
| chambers_1837 | 24 | 3 | 0.065 | 0.734 | zon of soubouti |
| chambers | 9 | 3 | 0.216 | 0.503 | CONDUCTED BY WILLIAM CHAMBERS, AUTHOR OF "THE BOOK OF SCOTLAND," "GAZETTEER OF SCOTLAND,"  |
| saturday_1843 | 5 | 3 | 0.071 | 0.527 | KNOWLEDGE. IT IS |
| chambers_1843 | 20 | 3 | 0.959 | 0.386 | talet eve talet eve talat |
