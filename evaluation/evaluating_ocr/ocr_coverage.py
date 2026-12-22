"""Part B of the OCR evaluation: where does every Document AI word end up?

For every page of every frozen v8 volume, the words Document AI read are matched
to the words in the pipeline's boxes (the regions CSV), grouped by where each box
goes. Matching is by word, per page: lowercase, punctuation removed (as Part A's
"normalised"), line-end hyphens rejoined on the pipeline's side only; the scan's stamp (HathiTrust / library lines) is
left out. A word the pipeline joined across a line end ("custom") is paired in
a second pass with the two halves Document AI read ("cus", "tom"). A word Document AI read
that is in no box on its page is "in no box"; a word in a box that Document AI
did not read on that page is "changed by the pipeline" (joins across boxes,
cleaned printer's marks, words broken or merged).

The pipeline keeps no word-by-word record, so the match is by counts: if a page
has five "the" in OCR and five in its boxes, all five are placed. Boxes are
filled in the order of DESTINATIONS, so a word printed in both a title and the
body is counted where it really is as long as each box's own counts allow.

Writes, in this folder:
  - ocr_coverage_pages.csv: one row per page, words per destination;
  - ocr_coverage_lost_lines.csv: every Document AI line with words in no box,
    with its position on the page (to look at on the page image);
  - ocr_coverage_changed_words.csv: words in boxes that Document AI did not read
    on that page, by page and destination;
  - ocr_coverage_summary.md: totals overall, by layout and by volume.

    ~/anaconda3/bin/python evaluation/evaluating_ocr/ocr_coverage.py
"""
from __future__ import annotations

import re
import string
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pipeline" / "yolo_output_article_extraction"))
from layout import load_page  # noqa: E402
from text import WATERMARK, docai_tokens, noise_line, volume_vocabulary  # noqa: E402

VERSION = "v8"
OUT = ROOT / "output" / "article_extraction" / VERSION
BUILD = {"penny", "saturday", "chambers", "chambers_1844"}  # build volumes; the rest are held-out tests

# (destination, roles) in the order boxes are filled
DESTINATIONS = [
    ("article: body text", ("text",)),
    ("article: front/back matter", ("front_matter", "back_matter", "_back_text", "_front_text")),
    ("article: title", ("title", "series_heading")),
    ("article: caption / words in picture", ("caption", "figure")),
    ("article: table", ("table",)),
    ("page furniture (by design)", ("furniture", "masthead", "imprint")),
    ("repeat scan (by design)", ("duplicate_page",)),
    ("dropped box", ("dropped",)),
]
# The scan's own stamp and library marks: not printed text, left out of the count.
SCAN_STAMP = re.compile(WATERMARK.pattern + r"|hathitrust|university of (?:michigan|illinois)|"
                        r"urbana-champaign|harvard (?:college|university)", re.I)
# Library marks matched only as a whole line, so body text naming a university stays.
LIBRARY_LINE = re.compile(r"^\W*(?:[A-Z]+ UNIVERSITY|UNIVERSITY OF [A-Z]+|[A-Z]+ COLLEGE LIBRARY)\W*$")
TOP, FOOT = 0.08, 0.93  # share of the page height: the head band and the foot band
MASTHEAD_DEPTH = 0.25  # an issue's opening page: its masthead reaches this far down
VOL_MARK = re.compile(r"^\W*VOL\.?\s*[IVXL]+\.?\W*$", re.I)  # printer's volume / signature mark
STAMP = "scan stamp (not printed; left out)"
NO_BOX = "in no box"
CHANGED = "changed by the pipeline"
ARTICLE = [d for d, _ in DESTINATIONS if d.startswith("article")]
PUNCT = set(string.punctuation) | set("\u2018\u2019\u201c\u201d\u2014\u2013\u00b7\u2020\u2021\u00a7\u00b6")


def words(text: str) -> list[str]:
    """Lowercase words, punctuation as a break (Part A's normalised words)."""
    return "".join(" " if c in PUNCT else c for c in str(text).lower()).split()


def docai_lines(volume: str, page: int):
    """Document AI's lines in its own reading order, each as (text, bbox)."""
    pg = load_page(volume, page)
    rows = defaultdict(list)
    for t in docai_tokens(pg):
        rows[t.line_no].append(t)
    lines = []
    for n in sorted(rows):
        row = sorted(rows[n], key=lambda t: t.start)
        bbox = (min(t.bbox[0] for t in row), min(t.bbox[1] for t in row),
                max(t.bbox[2] for t in row), max(t.bbox[3] for t in row))
        lines.append(("".join(t.text for t in row).strip(), bbox))
    return pg, lines


def box_words(regions: pd.DataFrame) -> dict[str, Counter]:
    """Words in the page's boxes by destination."""
    role_of = {role: d for d, roles in DESTINATIONS for role in roles}
    got = {d: Counter() for d, _ in DESTINATIONS}
    for r in regions.itertuples():
        text = "" if pd.isna(r.text) else str(r.text)
        if r.role == "text":
            for part in ("front_text", "back_text"):
                extra = getattr(r, part)
                if isinstance(extra, str) and extra.strip():
                    got[role_of["_" + part]].update(words(extra))
                    text = text.replace(extra, " ", 1)
        if r.role in role_of:
            got[role_of[r.role]].update(words(text))
        elif text.strip():
            raise SystemExit(f"unknown role {r.role} in {r.region_id}")
    return got


def split_pairs(word: str, pool: Counter):
    """Ways to cut word into two pieces that are both in pool."""
    for k in range(1, len(word)):
        a, b = word[:k], word[k:]
        if pool[a] and pool[b] and (a != b or pool[a] >= 2):
            yield a, b


def page_account(volume: str, page: int, regions: pd.DataFrame, issue_start: bool = False):
    pg, lines = docai_lines(volume, page)
    stamp = [SCAN_STAMP.search(t) is not None or LIBRARY_LINE.match(t) is not None for t, _ in lines]
    per_line = [words(t) for t, _ in lines]
    ocr = Counter(w for ws, st in zip(per_line, stamp) if not st for w in ws)
    stamp_words = Counter(w for ws, st in zip(per_line, stamp) if st for w in ws)
    boxes = box_words(regions)
    for d in boxes:  # the stamp read into a box is left out there too
        take = boxes[d] & stamp_words
        boxes[d] -= take
        stamp_words -= take
    left = ocr.copy()
    placed, made = {}, {}
    for d, _ in DESTINATIONS:
        take = boxes[d] & left
        placed[d] = sum(take.values())
        made[d] = boxes[d] - take
        left -= take
    # Second pass: a word cut at a line end is joined at one place by Document AI
    # and another by the pipeline ("cus-" | "tom" vs "custom"). Pair the halves.
    for d, _ in DESTINATIONS:
        for w in list(made[d].elements()):  # pipeline joined what OCR has as two words
            for a, b in split_pairs(w, left):
                left[a] -= 1; left[b] -= 1; made[d][w] -= 1
                placed[d] += 2
                break
    left = +left
    n_made = sum(sum((+c).values()) for c in made.values())
    row = {"volume": volume, "page": page, "ocr_words": sum(ocr.values()), **placed,
           NO_BOX: sum(left.values()), CHANGED: n_made, STAMP: sum(w for ws, st in zip(per_line, stamp)
                                                                   if st for w in [len(ws)])}
    vocab = volume_vocabulary(volume)
    lost = []
    for (text, bbox), ws, st in zip(lines, per_line, stamp):
        if st:
            continue
        gone = []
        for w in ws:
            if left[w] > 0:
                left[w] -= 1
                gone.append(w)
        if gone:
            y = (bbox[1] + bbox[3]) / 2 / pg.height
            known = [w for w in re.findall(r"[a-z]{3,}", text.lower()) if vocab[w] >= 2]
            letters = re.sub(r"[^A-Za-z]", "", text)
            capitals = bool(letters) and sum(c.isupper() for c in letters) / len(letters) > 0.6
            kind = ("printer's mark (VOL. ...)" if VOL_MARK.match(text)
                    else "OCR noise" if noise_line(text.strip(), vocab) or not known
                    else "head of page (masthead, running head)" if y < TOP
                    or (issue_start and y < MASTHEAD_DEPTH and (capitals or "Diffusion" in text))
                    else "foot of page (imprint, signature)" if y > FOOT
                    else "body of page")
            lost.append({"volume": volume, "page": page, "kind": kind, "lost_words": len(gone),
                         "line_words": len(ws),
                         "x_frac": round((bbox[0] + bbox[2]) / 2 / pg.width, 3),
                         "y_frac": round(y, 3),
                         "line": text, "lost": " ".join(gone)})
    changed = [{"volume": volume, "page": page, "destination": d, "word": w, "n": n}
               for d, c in made.items() for w, n in (+c).items()]
    return row, lost, changed


def pct(a, b) -> str:
    return f"{100 * a / b:.2f}%" if b else "n/a"


def main() -> None:
    rows, lost, changed = [], [], []
    for folder in sorted(p for p in OUT.iterdir() if p.is_dir()):
        v = folder.name
        regions = pd.read_csv(folder / f"{v}_regions.csv")
        pages = pd.read_csv(folder / f"{v}_pages.csv")
        layout = pages.magazine.iloc[0]
        for page, start in zip(pages.page, pages.issue_start.fillna(False).astype(bool)):
            row, lo, ch = page_account(v, int(page), regions[regions.page == page], start)
            changed += ch
            row.update(layout=layout, split="build" if v in BUILD else "test")
            rows.append(row)
            lost += lo
        print(f"{v}: {len(pages)} pages", flush=True)
    df = pd.DataFrame(rows)
    cols = [d for d, _ in DESTINATIONS] + [NO_BOX]
    df.to_csv(HERE / "ocr_coverage_pages.csv", index=False)
    lost_df = pd.DataFrame(lost).sort_values("lost_words", ascending=False)
    lost_df.to_csv(HERE / "ocr_coverage_lost_lines.csv", index=False)
    pd.DataFrame(changed).to_csv(HERE / "ocr_coverage_changed_words.csv", index=False)

    def table(by) -> list[str]:
        g = df.groupby(by)[["ocr_words", *cols, CHANGED]].sum()
        g["in an article"] = g[ARTICLE].sum(axis=1)
        out = [f"| {by} | OCR words | in an article | furniture | repeat scan | dropped box | in no box | changed |",
               "|---|---|---|---|---|---|---|---|"]
        for k, r in g.iterrows():
            n = r.ocr_words
            out.append(f"| {k} | {n:,} | {pct(r['in an article'], n)} | {pct(r['page furniture (by design)'], n)} | "
                       f"{pct(r['repeat scan (by design)'], n)} | {pct(r['dropped box'], n)} | "
                       f"{pct(r[NO_BOX], n)} | {pct(r[CHANGED], n)} |")
        return out

    total = df.ocr_words.sum()
    no_box = df[NO_BOX].sum()
    kinds = lost_df.groupby("kind").lost_words.sum()
    in_article = df[ARTICLE].sum().sum()
    by_page = lost_df[lost_df.kind == "body of page"].groupby(["volume", "page"]).lost_words.sum() \
        .sort_values(ascending=False)
    md = ["# OCR coverage: where every Document AI word ends up (v8)", "",
          "Part B of the OCR evaluation (see `ocr_evaluation_guide.md`). Written by `ocr_coverage.py`.", "",
          "## What this measures", "",
          "Part A asked whether Document AI reads the words correctly. Part B asks whether every word it "
          "read reaches the pipeline's output, and where. It needs no gold, so it covers every page of "
          "all 20 frozen v8 volumes.", "",
          "The gold article evaluations (`evaluation/evaluating_v8_article_extraction/` and earlier) check "
          "article *structure*: where each article starts and ends (by its first and last words), titles, "
          "front/back matter, issue numbers and dates. They do not look at the text between an article's "
          "first and last words, so a box or line lost mid-article would not show there. Part B checks "
          "exactly that: the *completeness* of the text. Together: Part A = words read correctly, "
          "gold evaluation = text put in the right articles, Part B = no text lost on the way.", "",
          "## Headline", "",
          f"- {pct(in_article, total)} of Document AI's words are in an article "
          f"({pct(df['article: body text'].sum(), total)} in body text).",
          f"- {pct(df['page furniture (by design)'].sum() + df['repeat scan (by design)'].sum(), total)} "
          "are set aside by design: running heads, page numbers, mastheads, imprints, and repeat-scan pages.",
          f"- {pct(no_box, total)} ({no_box:,} words) are in no box. Of these, "
          f"{kinds.get('body of page', 0):,} words ({pct(kinds.get('body of page', 0), total)} of all words) "
          "are body text, nearly all single words or word halves at the start or end of a line, "
          f"concentrated on a few pages (the 10 worst hold {by_page.head(10).sum():,} of them). Owen "
          "checked the five worst on the page images (2026-12-22): all are tilted or blurred scans, where "
          "box edges clip the start or end of lines (as in Part A's ocr_05), a limit of the scans rather "
          "than of the pipeline's rules. The rest are "
          "OCR noise from margins and rules, masthead lines, and printer's marks.",
          f"- {pct(df[CHANGED].sum(), total)} of words in the output were not read by Document AI on "
          "that page (made or altered by the pipeline).", "",
          "So the text the articles carry is, to within about a tenth of a percent, everything Document "
          "AI read on the printed pages.", "",
          "## How it works and its limits", "",
          "- Words are matched per page by count (lowercase, punctuation removed; Part A's normalised "
          "words). A word the pipeline joined across a line end is paired with the two halves Document AI "
          "read. The scan's own stamp (HathiTrust and library lines) is not printed text and is left out.",
          "- Matching by count cannot tell whether a word went into the *right* article on its page "
          "(Part A's ocr_05: line-start words put in a neighbouring paragraph still count as body text). "
          "That is what the gold evaluations' boundary checks cover.",
          "- For a common word (\"the\", \"his\") missing on a page, the line it is pinned to in "
          "`ocr_coverage_lost_lines.csv` is a guess; the page and the word are right.",
          "- Kinds of lost line are set by rule: OCR noise (the pipeline's own noise test, or no word "
          f"known in the volume); head of page (top {TOP:.0%}, or masthead capitals on an issue's first "
          f"page down to {MASTHEAD_DEPTH:.0%}); foot of page (bottom {1 - FOOT:.0%}); printer's mark "
          "(VOL. ...); otherwise body of page.", "",
          f"{len(df)} pages in {df.volume.nunique()} volumes, {total:,} Document AI words "
          "(normalised: lowercase, punctuation removed; a word cut at a line end counts as two).", "",
          "## Overall", "| destination | words | share |", "|---|---|---|",
          *[f"| {c} | {df[c].sum():,} | {pct(df[c].sum(), total)} |" for c in cols],
          f"| **total** | **{total:,}** | 100% |",
          f"| {CHANGED} (words in boxes not read by Document AI on that page) | {df[CHANGED].sum():,} | "
          f"{pct(df[CHANGED].sum(), total)} |",
          f"| {STAMP} | {df[STAMP].sum():,} | |", "",
          "## By layout", *table("layout"), "",
          "## Build vs held-out test volumes", *table("split"), "",
          "## By volume", *table("volume"), "",
          "## What the words in no box are", "Each Document AI line with words in no box, by kind "
          f"(head band = top {TOP:.0%} of the page, foot band = bottom {1 - FOOT:.0%}).", "",
          "| kind | lines | words in no box | share of all OCR words |", "|---|---|---|---|",
          *[f"| {k} | {len(g)} | {g.lost_words.sum():,} | {pct(g.lost_words.sum(), total)} |"
            for k, g in lost_df.groupby("kind")], "",
          "## Pages losing the most body text", "",
          "| volume | page | body words in no box |", "|---|---|---|",
          *[f"| {v} | {p} | {n} |" for (v, p), n in by_page.head(10).items()], "",
          "## Largest body-of-page lines in no box (to check on the page image)", "",
          "| volume | page | lost words | y | x | line |", "|---|---|---|---|---|---|",
          *[f"| {r.volume} | {r.page} | {r.lost_words} of {r.line_words} | {r.y_frac} | {r.x_frac} | {r.line[:90]} |"
            for r in lost_df[lost_df.kind == "body of page"].head(25).itertuples()], "",
          "## Largest lines in no box (all kinds)",
          "All of them are in `ocr_coverage_lost_lines.csv` (x/y = centre of the line as a share of the page).", "",
          "| volume | page | lost words | y | x | line |", "|---|---|---|---|---|---|",
          *[f"| {r.volume} | {r.page} | {r.lost_words} | {r.y_frac} | {r.x_frac} | {r.line[:90]} |"
            for r in lost_df.head(25).itertuples()]]
    (HERE / "ocr_coverage_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:20]))


if __name__ == "__main__":
    main()
