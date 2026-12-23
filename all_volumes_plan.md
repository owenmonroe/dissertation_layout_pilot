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
   - **The data folder:** a new folder in the home folder (not the
     iCloud-synced Desktop), created together with Owen. Anything done
     outside the repo (creating, writing, deleting) is planned and done
     together, step by step, with great caution (Owen, 2026-12-22).
   - **Nothing is ever written to `dissertation_texts`** (Owen, decided): the
     source PDFs are read only. `images_dir`, which now saves page images
     next to the PDF, must be changed to the data folder first (risk 3).
2. **Volume keys.** HathiTrust ID for each file, a readable key for each
   printed volume (see "Keys" below); decide before the run, so every output
   and table uses the final keys.
3. **The volume list, and splitting two-volume PDFs (important).** The 35
   source PDFs are listed below ("The source PDFs"). 15 of them bind two
   printed volumes in one book; each must be split by page range into its
   two volumes before the run (50 printed volumes in all). Then build the
   file and volume tables. Chambers vols 7 and 10 are left out (no scan
   found).
   - **Owen checks every split point by hand** (decided, risk 6).
   - **Owen cleans the PDFs by hand** (decided, risk 1): deletes blank pages
     and HathiTrust or library scan pages before the run.
   - **Editions** may be a complex idea for keying: Owen to check each volume,
     and to check and describe Chambers vol. 9 (the American reprint).
4. **Model runs, storage and cost.** Page images, DocLayout-YOLO and Document
   AI for every page (`pipeline/run_volume.py`): about 14,000 pages, about
   $20 of Document AI, and page images too big to keep. See the note "Scale,
   storage, cost, and which repo" below.
   - **Whole-volume runs first** (decided, Owen; risk 1): three whole volumes
     (one Penny, one Saturday two-volume file, one Chambers), read and timed,
     before the other 47.
   - **The setup code is checked to change no results** (risk 4).
5. **Checks on every volume, by script:**
   - the issue sequence: numbers rise by exactly one (issues always count up
     one by one, Owen) and dates by a week, with no gaps or repeats; every
     `inferred` issue whose number was read is listed for a look (risk 2);
   - the OCR coverage count (`evaluation/evaluating_ocr/ocr_coverage.py`),
     flagging pages where unusually many words fall out;
   - the printed-index check (`volume_index.py`), where a volume has an index;
   - the regression check (`check_verified.py`), to confirm the code is v8;
   - a look at pages the run flags (no masthead found, unread issue numbers,
     repeat scans).
6. **Afterwards:**
   - topic modelling on the full corpus (a new topic-count sweep), then the
     co-occurrence and juxtaposition analysis;
   - a taxonomy of article forms (title, epigraph, byline, series heading and
     so on): an idea in `article_forms_taxonomy_plan.md` (Owen, 2026-12-22).

## Risks before the full run (2026-12-22)

Storage is planned for (below). These are the other problem points, roughly
by risk, with Owen's decisions where made. Points 1, 3 and 4 are setup work
to finish before the first volume; point 2 becomes a script check on every
volume.

**1. Whole volumes hold pages the pipeline has never seen (biggest risk).**
Every test so far ran on extracts of 2–3 issues with hand-chosen page ranges.
A whole HathiTrust PDF also has the HathiTrust notice page, library or Google
scan pages, the title page, preface, contents and index, plates, blank
pages, maps, and in a two-volume file a second set of these partway through.
These could become junk articles or false issue starts.
- **Owen will clean the PDFs by hand** (decided): go through each file and
  delete blank and scan pages before the run.
- Each volume's page range (`pages=`) covers only its issues; its index pages
  are set apart (`index_pages=`).
- **Whole-volume runs first (decided, Owen):** before all 50 volumes, run
  three whole volumes (one Penny, one Saturday two-volume file, one
  Chambers) and read the output: junk articles, issue starts, the issue and
  date sequence, the index check.

**2. Issue numbers across a whole volume (about 52 issues in a row).** Issues
always count up one by one (Owen). How the pipeline reads them now:
- **The masthead first:** each issue's number is read from its masthead (or,
  in Penny from 1841, the "No. N." at the page foot).
- **Then the neighbours** (`infer_from_neighbours`, v3 d2): within a run of
  issues whose printed pages follow on, the numbers must rise by one. The
  starting number the most issues agree on wins. An unread number is filled
  in, and a read number that disagrees is replaced (marked `inferred` in
  `issue_check`), unless it is one OCR-confusable digit off ("3" read as
  "8"), which is corrected instead. Breaks in the sequence that remain are
  flagged as gaps or restarts.
- **The risk:** neighbour inference and page counting have only seen three
  issues at a time. A missing or repeated scan page can make issues look
  continuous when they aren't, and the vote then overwrites a correctly
  read number. This happened with Penny No. 200, read as 206 in the v7 test,
  because the extract skipped issues. Chambers 1844 reads its printed page
  number on only 2 of 16 pages and counts on from those.
- **Check, by script, on every volume:** numbers rise by exactly one, dates
  by exactly a week (allowing for monthly supplements), with no gaps or
  repeats; and every `inferred` issue where a number *was read* is listed
  for a look.

**3. Nothing may be written to the `dissertation_texts` folder (Owen,
decided).** The source PDFs in `~/Desktop/dissertation_texts/primary_texts/`
are read only. Two things now break this:
- **`images_dir`** (`magazine_rules_config.py`, line 137) is the folder where
  the page images made from a volume's PDF are saved, for YOLO, Document AI
  and extraction to read. It is set to "next to the PDF"
  (`<PDF folder>/images/<volume>_images/`). Run on the source PDFs as it is,
  it would write hundreds of GB of images into `dissertation_texts`, which is
  also on the iCloud-synced Desktop. **It must be changed** to put images in
  the data folder (e.g. `~/dissertation_data/full_run/images/`), along with
  the other two output paths (see "How the pipeline would write outside the
  repo").
- **Deleting images after each volume** (decided) is not built yet.

**4. The setup code must not change results.** The full run needs new code:
the data folder, the new keys, the volume table, image deletion. None of it
touches a rule. Before the run: `check_verified.py` still passes, and a
re-run of one v8 test volume gives identical output. Then the full run is
v8, and is recorded as such in `run_info.json`.

**5. Years never sampled.** The rules come from extracts of about 19
volumes. Not used for article rules: Penny 1833–34, 1837, 1839–42; Saturday
1833, 1835–36, 1839, 1841–42; Chambers 1833–35, 1842. (The v7 masthead check's
84 single pages came from across the magazines, so some of these years'
mastheads have been seen.) A layout or masthead change in one of these would
show as missed issue starts or odd articles, which the checks in point 2 and
the whole-volume runs catch. Penny's foot numbers were seen on
1843–44 only, and are assumed from 1841.

**6. Volume splits are checked by hand (Owen, decided).** For each of the 15
two-volume files, Owen finds and checks the page where the second volume
starts; one wrong boundary would mislabel a whole volume.

**7. Smaller points.**
- Document AI has no retry: a network or quota error stops the run. A re-run
  skips pages already done, so nothing is paid twice; a long run may need
  restarting by hand.
- Time YOLO and Document AI on one whole volume (part of point 1) to know how
  long 14,000 pages takes.
- A Google billing budget alert before starting.
- Each volume needs its own index page range; later indexes' OCR is often
  scrambled, which only weakens the index check (it flags, never changes
  articles).

**8. For the analysis, not the run.**
- **Chambers vol. 9** (American reprint): Owen to check and describe the
  volume.
- **Editions:** what an edition is, for keying, may be complex; Owen to check
  each volume (see "Volume keys" below).
- **Chambers has no 1838 or 1841:** counts by year must allow for it.
- **Many articles (accepted, Owen):** splits at section headings in long
  articles are hard to avoid, and will add up over 14,000 pages, so article
  counts run somewhat high. No text is lost, and many articles is the
  project's result anyway.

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

### The source PDFs (Owen, 2026-12-22)

35 PDF files, downloaded from HathiTrust, kept in
`~/Desktop/dissertation_texts/primary_texts/` (`chambers_pdf/`, `penny_pdf/`,
`saturday_pdf/`). The
file names are Owen's:
`<magazine>_v<volume(s)>_<year(s)>_<HathiTrust ID>-<download number>.pdf`. In
the ID, HathiTrust's `.` is written `-`, and `:/` in an ark ID is written
`--`. The trailing number is the download number, not part of the ID. Where
the volume field has two numbers (`v2.3`), **the file holds two magazine
volumes in one book**, with a new cover page and index partway through.

**Chambers's Edinburgh Journal** (9 files):

| File | Volume(s) | Years | HathiTrust ID |
|---|---|---|---|
| `chambers_v1.2_1832.33_hvd-hwrgz7-1779381321.pdf` | 1–2 | 1832–33 | `hvd.hwrgz7` |
| `chambers_v3.4_1834.35_uiug-30112000009065-1779382888.pdf` | 3–4 | 1834–35 | `uiug.30112000009065` |
| `chambers_v5_1836_cub-u183015751894-1796848152.pdf` | 5 | 1836 | `cub.u183015751894` |
| `chambers_v6_1837_mdp-39015035107351-1779390403.pdf` | 6 | 1837 | `mdp.39015035107351` |
| `chambers_v8_1839_mdp-39015024480603-1779384859.pdf` | 8 | 1839 | `mdp.39015024480603` |
| `chambers_v9_1840_mdp-39015027997538-1779385809.pdf` | 9 (American reprint) | 1840 | `mdp.39015027997538` |
| `chambers_v11_1842_gri-ark--13960-s20dm4nwhkx-1779387189.pdf` | 11 | 1842 | `gri.ark:/13960/s20dm4nwhkx` |
| `chambers_v12_1843_mdp-39015011939967-1779388147.pdf` | 12 | 1843 | `mdp.39015011939967` |
| `chambers_v1.2_1844_osu-32435063076053-1779389330.pdf` | new series 1–2 | 1844 | `osu.32435063076053` |

- **Gaps: vol. 7 (1838) and vol. 10 (1841) are left out.** Owen could not
  find a scan of either anywhere (2026-12-22). The study's Chambers run has
  no 1838 or 1841, which the analysis must allow for (e.g. counts by year).
- **Vol. 9 is an American reprint** (`chambers_1840` in the pipeline), and not
  all of it may be US-printed (Owen, 2026-12-02).

**The Penny Magazine** (13 files, vols 1–13, 1832–1844, one volume each):

| File | Volume | Year | HathiTrust ID |
|---|---|---|---|
| `penny_v1_1832_inu-30000093220105-1779725606.pdf` | 1 | 1832 | `inu.30000093220105` |
| `penny_v2_1833_inu-30000093220139-1779737352.pdf` | 2 | 1833 | `inu.30000093220139` |
| `penny_v3_1834_inu-30000093219446-1779738122.pdf` | 3 | 1834 | `inu.30000093219446` |
| `penny_v4_1835_inu-30000093219461-1779826811.pdf` | 4 | 1835 | `inu.30000093219461` |
| `penny_v5_1836_inu-30000093219388-1779827694.pdf` | 5 | 1836 | `inu.30000093219388` |
| `penny_v6_1837_inu-30000093219396-1779828133.pdf` | 6 | 1837 | `inu.30000093219396` |
| `penny_v7_1838_inu-30000093219412-1779828983.pdf` | 7 | 1838 | `inu.30000093219412` |
| `penny_v8_1839_inu-30000093219420-1779830830.pdf` | 8 | 1839 | `inu.30000093219420` |
| `penny_v9_1840_inu-30000093219438-1779831434.pdf` | 9 | 1840 | `inu.30000093219438` |
| `penny_v10_1841_mdp-39015027615551-1779832164.pdf` | 10 | 1841 | `mdp.39015027615551` |
| `penny_v11_1842_mdp-39015012315340-1779832812.pdf` | 11 | 1842 | `mdp.39015012315340` |
| `penny_v12_1843_mdp-39015068360489-1779833438.pdf` | 12 | 1843 | `mdp.39015068360489` |
| `penny_v13_1844_mdp-39015068360471-1779834046.pdf` | 13 | 1844 | `mdp.39015068360471` |

**The Saturday Magazine** (13 files, vols 1–25, 1832–1844; two volumes a
file from vol. 2):

| File | Volume(s) | Year(s) | HathiTrust ID |
|---|---|---|---|
| `saturday_v1_1832_osu-32435051594604-1779834449.pdf` | 1 | 1832 | `osu.32435051594604` |
| `saturday_v2.3_1833_pur1-32754080987997-1779835172.pdf` | 2–3 | 1833 | `pur1.32754080987997` |
| `saturday_v4.5_1834_pur1-32754080988003-1779835750.pdf` | 4–5 | 1834 | `pur1.32754080988003` |
| `saturday_v6.7_1835_pur1-32754080987799-1779836378.pdf` | 6–7 | 1835 | `pur1.32754080987799` |
| `saturday_v8.9_1836_pur1-32754080987807-1779837072.pdf` | 8–9 | 1836 | `pur1.32754080987807` |
| `saturday_v10.11_1837_mdp-39015082315519-1779837813.pdf` | 10–11 | 1837 | `mdp.39015082315519` |
| `saturday_v12.13_1838_mdp-39015082315667-1779838465.pdf` | 12–13 | 1838 | `mdp.39015082315667` |
| `saturday_v14.15_1839_mdp-39015082315501-1779841795.pdf` | 14–15 | 1839 | `mdp.39015082315501` |
| `saturday_v16.17_1840_mdp-39015082316178-1779845302.pdf` | 16–17 | 1840 | `mdp.39015082316178` |
| `saturday_v18.19_1841_mdp-39015082315659-1779842682.pdf` | 18–19 | 1841 | `mdp.39015082315659` |
| `saturday_v20.21_1842_mdp-39015050959959-1779848292.pdf` | 20–21 | 1842 | `mdp.39015050959959` |
| `saturday_v22.23_1843_umn-319510027993869-1779851393.pdf` | 22–23 | 1843 | `umn.319510027993869` |
| `saturday_v24.25_1844_pst-000053163318-1779852132.pdf` | 24–25 | 1844 | `pst.000053163318` |

- A duplicate copy of the v2.3 file (`saturday_v2.3_1833.34_…`, same
  HathiTrust ID and download number) was deleted (Owen, 2026-12-22).

**Two-volume files must be split. Important (Owen, 2026-12-22).** The 35
files hold 50 printed volumes: 15 files bind two volumes in one book
(Chambers v1.2, v3.4 and new series v1.2; Saturday v2.3 to v24.25). The
second volume starts partway through, with its own cover page, title page
and index. The pipeline works per printed volume (issue numbering restarts,
the volume index, volume marks such as "VOL. XII."), so before the run:
1. find the page where the second volume starts in each two-volume file (its
   cover or title page);
2. record both volumes' page ranges in the volume table (one row per printed
   volume, both with the same HathiTrust ID);
3. run each printed volume separately on its page range, with its own index
   pages. The PDF itself need not be cut: the page range is enough.

### Keys: HathiTrust ID for the file, a readable key for the printed volume (suggestion, not decided)

Owen suggested keying files and volumes by HathiTrust ID (2026-12-22).

- **For the file, yes.** The ID is unique for each scanned book, never
  changes, and leads straight back to the scan. The volume table should carry
  it for every volume, and `run_info.json` should record it.
- **It can't be the only key:**
  - a two-volume file would give two magazine volumes the same key;
  - IDs are hard to read in tables and file names (`mdp-39015082315519`).
- **Suggestion: two levels.**
  - A **file table** keyed by HathiTrust ID: file name, page count.
  - A **volume table** with one row per printed volume, keyed by a readable
    key: magazine, volume number and, where needed, edition (`penny_v05`,
    `saturday_v02`, `saturday_v03`, `chambers_v09_us`, `chambers_ns_v01`).
    Each row records its HathiTrust ID and its page range in the file (where
    the second cover page and index start), plus its years and first and last
    issue dates.

This joins up with the note below on naming by volume number and edition.

### Scale, storage, cost, and which repo the full run lives in (Owen, 2026-12-22; partly decided)

**The scale.** About 12 files of about 400 pages for each of the three
magazines: roughly **35 files (50 printed volumes) and 14,000 pages**, 30 times the 478 pages of
all v8 volumes so far.

**What each page costs in disk space**, measured on the v8 volumes:

| Item | Per page | Full run (about 14,000 pages) | Needed after the run? |
|---|---|---|---|
| Source PDF | about 1 MB | about 15–20 GB | yes: everything can be remade from it |
| Page image (PNG, 300 DPI) | **about 22 MB** | **about 320 GB** | no: remade from the PDF in minutes |
| Document AI JSON (slim) | 0.4–2 MB | about 10–15 GB | yes: costs money to remake |
| YOLO JSON | about 7 KB | about 100 MB | yes (cheap to remake) |
| Extraction output | about 0.6 MB | about 9 GB | the tables, yes; check images, only for pages being looked at |
| — of which check images | about 0.4 MB | about 6 GB | |
| — of which `articles.sqlite` | about 26 KB | about 400 MB | yes: this is the corpus |

- **Page images are the problem.** At about 320 GB they would nearly fill this
  computer's free disk (354 GB). Suggestion: make each volume's images, run
  YOLO and Document AI on them, extract, then delete them. The pipeline
  reads images for printed rules, figure crops and check images, so they
  must exist during extraction, but not after it. Keep them only for pages
  being looked at.
- **Git can't hold the full run.** The repo's history is already 4.7 GB.
  GitHub refuses files over 100 MB and works poorly with repos of many GB.
  The full-run data should stay out of git entirely.

**Document AI cost.** From `docai_model_documentation.md`: the first 1,000
pages a month are free, then $1.50 per 1,000 pages. About 14,000 pages comes
to about **$20** in one month. The free tier alone would take over a year. So
cost is small, but check the current price and set a billing budget alert
before starting. A whole page is one page, so there is no saving from
cropping. Re-running Document AI should be avoided: keep its slim JSON as
the one costly output.

**Which repo? Decided (Owen, 2026-12-22):** the full run is done from
**this repo**, which holds the frozen v8 code, its tag and every evaluation.
Closer analysis of the output (topic modelling, juxtaposition) goes in a
**separate repo later**, reading the full-run corpus.

**Where the full-run data lives. Decided (Owen, 2026-12-22):** outside git,
in three places: the computer, an external drive, and Microsoft OneDrive.
- It has to be outside *git*. It doesn't strictly have to be outside the repo
  folder, since a git-ignored folder would do. Suggestion: a folder outside the
  repo (e.g. `~/dissertation_data/full_run/`), so nothing can be committed by
  accident, the repo stays small, and the later analysis repo can read the
  same folder. The pipeline now writes to repo paths (`output/…`, the model
  output folders in `magazine_rules_config.py`), so it needs a setting for
  the data folder: a small code change, made and tested before the run.
- **Run on the computer's local folder**, then copy each finished volume to
  the external drive and to OneDrive. Don't run the pipeline inside a
  OneDrive-synced folder (sync conflicts while files are written; cloud-only
  files are placeholders until downloaded).

**How the pipeline would write outside the repo (checked 2026-12-22; no code
changed yet).** Python can write anywhere on the computer, so this is easy.
Three places decide where things go, each now "repo root + relative path":
1. **Extraction output:** `OUT_ROOT` in
   `pipeline/yolo_output_article_extraction/run_extraction.py` (line 63).
2. **Model output** (YOLO and Document AI JSON): `MODEL_OUTPUT_DIRS` in
   `pipeline/yolo_output_article_extraction/magazine_rules_config.py`, one
   folder per split.
3. **PDFs and page images:** each volume's `pdf` path in the same file; page
   images go next to the PDF (`images_dir`).

In Python, joining the repo root to a full path (`/Users/owenmonroe/…`) gives
the full path. So the change is one setting, the data folder, used by the
full-run volumes only:
- extraction output, model output and page images go to the data folder;
- the PDFs are read from where they are kept.

That is about 10–20 lines, tested on one volume before the run. The frozen v8
rules don't change, and the test volumes keep writing where they do now.

**Not on the Desktop: iCloud (Owen, 2026-12-22).** The Desktop and Documents
are synced to iCloud (confirmed by Owen; the setting stays on). A data
folder there would be
uploaded as it is written, including tens of GB of page images made and
deleted volume by volume. Suggestion: a folder in the home folder that
iCloud doesn't sync, e.g. `~/dissertation_data/` (`/Users/owenmonroe/
dissertation_data/`), with the page images at least kept there. The repo
itself is in `~/Desktop/GitHub/`, so it is synced too. That's fine while
the big files are git-ignored and short-lived, but worth knowing; moving
the repo out of the Desktop is an option.

**Page images are made, used and deleted. Decided (Owen, 2026-12-22):** for
each volume: make its images from the PDF, run YOLO and Document AI, extract,
then delete the images. Keep only the images of pages being checked. They can
always be remade from the PDF.

**Delete the pilot's page images (to do; Owen, 2026-12-22).** The page images
made while building and testing v1–v8 are git-ignored, so they use local disk
only (about 14 GB), not repo space. They are redundant: every one can be
remade from its PDF. To delete once the full run is set up (each folder is
listed in `.gitignore` under "Page images"):
- `build_texts/images/`, `build_texts/v7_masthead_check/images/`,
  `build_texts/v8_chambers_1844/images/`;
- `evaluation/evaluating_v2…v8_article_extraction/test_text(s)_extraction_v*/images/`;
- the boxed images in `output/output_images_json_*` (git-ignored `*.png`).

Before deleting, check nothing still points at them. The v8 outputs'
`pages.csv` (`page_image`) and the OCR evaluation crops were made from them,
but the crops are saved separately. Remaking an image needs only its PDF and
`venv_build_test/pdf_to_images.py`.

**Open questions for Owen:**
- The data folder's exact name, and its place on the external drive and
  OneDrive. On the computer it will be a new folder in the home folder
  (Owen, 2026-12-22), not on the iCloud-synced Desktop. Anything done outside
  the repo (creating, writing, deleting) is planned and done together, with
  great caution (Owen).
- Whether to rename this repo (GitHub keeps redirects from the old name).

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
