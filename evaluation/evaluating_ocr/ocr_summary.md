# OCR evaluation: Document AI vs blind transcription

Boxes scored: 40 of 40

Rates are micro-averaged (total edits / total reference length).
Illegible words ([?]) left out: 0

## How to read the tables

- **raw_ocr**: Document AI's own words inside the box. Measures OCR accuracy.
- **pipeline_text**: the v8 region text, i.e. what the articles contain. Adds the pipeline's own effects (words assigned to another region, lines joined in, broken words).
- **CER / WER**: character / word error rate = edits (insertions + deletions + substitutions) needed to turn the gold into the OCR, divided by the gold's length.
- **printed**: capitals and punctuation count; each punctuation mark is its own token, so spacing around punctuation never counts.
- **norm** (main figure): lowercased, punctuation removed. What word-based analysis sees.
- **ref words**: words in the gold (normalised count).

## Overall
| group | text | boxes | ref words | CER printed | WER printed | CER norm | WER norm |
|---|---|---|---|---|---|---|---|
| all | pipeline_text | 40 | 5548 | 0.85% | 1.30% | 0.81% | 1.10% |
| all | raw_ocr | 40 | 5548 | 0.42% | 0.86% | 0.39% | 0.67% |

## Overall without ocr_05
ocr_05 is a tilted Penny 1843 page: 11 line-start words fall outside the box (a region-boundary loss, not a misreading).

| group | text | boxes | ref words | CER printed | WER printed | CER norm | WER norm |
|---|---|---|---|---|---|---|---|
| all but ocr_05 | pipeline_text | 39 | 5352 | 0.40% | 0.86% | 0.36% | 0.62% |
| all but ocr_05 | raw_ocr | 39 | 5352 | 0.23% | 0.64% | 0.18% | 0.43% |

## By layout
| group | text | boxes | ref words | CER printed | WER printed | CER norm | WER norm |
|---|---|---|---|---|---|---|---|
| chambers | pipeline_text | 10 | 992 | 1.16% | 1.73% | 1.09% | 1.41% |
| chambers | raw_ocr | 10 | 992 | 0.20% | 0.52% | 0.17% | 0.40% |
| chambers_ns | pipeline_text | 10 | 1988 | 0.13% | 0.60% | 0.07% | 0.25% |
| chambers_ns | raw_ocr | 10 | 1988 | 0.13% | 0.60% | 0.07% | 0.25% |
| penny | pipeline_text | 10 | 1146 | 2.37% | 2.84% | 2.34% | 2.71% |
| penny | raw_ocr | 10 | 1146 | 1.14% | 1.77% | 1.11% | 1.48% |
| saturday | pipeline_text | 10 | 1422 | 0.40% | 0.78% | 0.39% | 0.77% |
| saturday | raw_ocr | 10 | 1422 | 0.40% | 0.78% | 0.39% | 0.77% |

## By year
| group | text | boxes | ref words | CER printed | WER printed | CER norm | WER norm |
|---|---|---|---|---|---|---|---|
| 1834 | pipeline_text | 2 | 324 | 0.92% | 1.63% | 0.92% | 1.85% |
| 1834 | raw_ocr | 2 | 324 | 0.92% | 1.63% | 0.92% | 1.85% |
| 1835 | pipeline_text | 2 | 379 | 0.00% | 0.00% | 0.00% | 0.00% |
| 1835 | raw_ocr | 2 | 379 | 0.00% | 0.00% | 0.00% | 0.00% |
| 1836 | pipeline_text | 4 | 518 | 0.00% | 0.00% | 0.00% | 0.00% |
| 1836 | raw_ocr | 4 | 518 | 0.00% | 0.00% | 0.00% | 0.00% |
| 1837 | pipeline_text | 4 | 548 | 0.59% | 0.94% | 0.56% | 0.91% |
| 1837 | raw_ocr | 4 | 548 | 0.46% | 0.78% | 0.43% | 0.73% |
| 1838 | pipeline_text | 4 | 349 | 0.47% | 1.17% | 0.37% | 0.57% |
| 1838 | raw_ocr | 4 | 349 | 0.47% | 1.17% | 0.37% | 0.57% |
| 1839 | pipeline_text | 2 | 82 | 10.72% | 14.58% | 10.33% | 12.20% |
| 1839 | raw_ocr | 2 | 82 | 0.22% | 1.04% | 0.22% | 1.22% |
| 1840 | pipeline_text | 4 | 510 | 0.04% | 0.17% | 0.00% | 0.00% |
| 1840 | raw_ocr | 4 | 510 | 0.04% | 0.17% | 0.00% | 0.00% |
| 1843 | pipeline_text | 6 | 681 | 3.71% | 4.56% | 3.70% | 4.70% |
| 1843 | raw_ocr | 6 | 681 | 1.71% | 2.79% | 1.70% | 2.64% |
| 1844 | pipeline_text | 12 | 2157 | 0.17% | 0.63% | 0.11% | 0.28% |
| 1844 | raw_ocr | 12 | 2157 | 0.17% | 0.63% | 0.11% | 0.28% |

## What the remaining errors are (printed tokens)
Every token difference, classified by hand against the crops (`ocr_error_categories.csv`; full list in `ocr_word_errors.csv`). Dash and punctuation rows do not affect the normalised rates.

| error type | raw OCR | pipeline text | share of raw |
|---|---|---|---|
| Words lost at box edge (page tilt) | 16 | 16 | 29% |
| Line-end hyphen handled wrongly | 7 | 7 | 12% |
| Dash dropped | 7 | 7 | 12% |
| Punctuation mark missed or misread | 6 | 6 | 11% |
| Word read twice | 6 | 6 | 11% |
| Misread characters | 6 | 6 | 11% |
| Words out of order | 4 | 4 | 7% |
| Dash dropped, words run together | 3 | 3 | 5% |
| Word dropped | 1 | 1 | 2% |
| Pipeline: words assigned to another region | 0 | 15 | 0% |
| Pipeline: line from outside the box joined in | 0 | 9 | 0% |
| Pipeline: line break kept inside a word | 0 | 4 | 0% |
| **total** | **56** | **84** | |

## Worst 10 boxes (raw OCR, normalised CER)
| sample | volume | pdf page | CER norm | WER norm | CER printed |
|---|---|---|---|---|---|
| ocr_05 | penny_1843 | 20 | 5.77% | 7.14% | 5.76% |
| ocr_14 | saturday_1834 | 28 | 3.08% | 4.35% | 3.07% |
| ocr_25 | chambers_1837 | 12 | 3.01% | 5.17% | 2.95% |
| ocr_07 | penny_1844 | 10 | 0.81% | 0.76% | 0.80% |
| ocr_19 | saturday_1838 | 18 | 0.72% | 1.18% | 0.72% |
| ocr_22 | chambers_1839 | 11 | 0.64% | 3.57% | 0.64% |
| ocr_13 | saturday_1834 | 27 | 0.57% | 1.44% | 0.57% |
| ocr_31 | chambers_1844_test | 31 | 0.42% | 0.47% | 0.42% |
| ocr_15 | saturday_1843 | 19 | 0.41% | 2.00% | 0.41% |
| ocr_17 | saturday_1837 | 25 | 0.36% | 0.41% | 0.36% |
