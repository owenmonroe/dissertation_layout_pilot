"""Score Document AI OCR against Owen's blind transcriptions of 40 sample boxes.

Reference  = transcriptions/ocr_NN.txt (what is printed inside the red frame).
Hypotheses = raw_ocr       (Document AI words whose centre is inside the frame)
             pipeline_text (the v8 region text: what the articles actually contain)

Metrics: CER (characters) and WER (words), each "as printed" and "normalised"
(lowercase, punctuation removed). Totals are micro-averaged: total edits /
total reference length, so long boxes weigh more than short ones.

An illegible word typed as [?] matches whatever one word the OCR has there, and
is left out of both the word and character counts.

Usage:
    python score_ocr.py --test     # run the edit-distance self-tests
    python score_ocr.py            # score all boxes with a transcription
"""
from __future__ import annotations

import argparse
import csv
import re
import string
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHEET = HERE / "ocr_sample_sheet.csv"
OCR_TEXT = HERE / "ocr_sample_ocr_text.csv"
TRANS_DIR = HERE / "transcriptions"
OUT_CSV = HERE / "ocr_scores.csv"
OUT_MD = HERE / "ocr_summary.md"
ILLEGIBLE = "[?]"
HYPS = ("raw_ocr", "pipeline_text")


# ---------------------------------------------------------------- edit distance
def levenshtein(ref, hyp, wild=None) -> int:
    """Insertions + deletions + substitutions turning ref into hyp.
    Works on strings (characters) or lists (words). A ref item equal to `wild`
    matches any single hyp item, or nothing, at no cost."""
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        is_wild = wild is not None and r == wild
        cur = [prev[0] + (0 if is_wild else 1)]
        for j, h in enumerate(hyp, 1):
            sub = 0 if (r == h or is_wild) else 1
            cur.append(min(prev[j] + (0 if is_wild else 1), cur[j - 1] + 1, prev[j - 1] + sub))
        prev = cur
    return prev[-1]


def align_words(ref: list[str], hyp: list[str]) -> list[tuple[int | None, int | None]]:
    """Word alignment (same costs as levenshtein, [?] wild) as (ref_i, hyp_j) pairs."""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    dele = [0] + [0 if w == ILLEGIBLE else 1 for w in ref]   # cost of deleting ref[i-1]
    for i in range(1, n + 1):
        d[i][0] = d[i - 1][0] + dele[i]
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sub = 0 if (ref[i - 1] == hyp[j - 1] or ref[i - 1] == ILLEGIBLE) else 1
            d[i][j] = min(d[i - 1][j] + dele[i], d[i][j - 1] + 1, d[i - 1][j - 1] + sub)
    pairs, i, j = [], n, m
    while i or j:
        if i and j and d[i][j] == d[i - 1][j - 1] + (
                0 if (ref[i - 1] == hyp[j - 1] or ref[i - 1] == ILLEGIBLE) else 1):
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and d[i][j] == d[i - 1][j] + dele[i]:
            pairs.append((i - 1, None)); i -= 1
        else:
            pairs.append((None, j - 1)); j -= 1
    return pairs[::-1]


def drop_illegible(ref: list[str], hyp: list[str]) -> tuple[list[str], list[str]]:
    """Remove each [?] from ref and the hyp word aligned to it (if any)."""
    if ILLEGIBLE not in ref:
        return ref, hyp
    skip_h = {j for i, j in align_words(ref, hyp)
              if i is not None and j is not None and ref[i] == ILLEGIBLE}
    return ([w for w in ref if w != ILLEGIBLE],
            [w for k, w in enumerate(hyp) if k not in skip_h])


# ---------------------------------------------------------------- normalising
QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                        "\u2014": "-", "\u2013": "-", "\u00a0": " "})
PUNCT = set(string.punctuation) | {"\u00b7", "\u2020", "\u2021", "\u00a7", "\u00b6"}


def as_printed(text: str) -> list[str]:
    """Keyboard- and spacing-level clean-up only: NFC, curly quotes/dashes to ASCII,
    '--' to '-', no spaces around dashes or before , ; : . ! ? (print spacing is
    ambiguous), whitespace collapsed. Spelling, capitals and punctuation are kept."""
    t = unicodedata.normalize("NFC", text).translate(QUOTES)
    t = re.sub(r"-{2,}", "-", t)
    t = re.sub(r"\s*-\s*", "-", t)
    t = re.sub(r"\s+([,;:.!?])", r"\1", t)
    return t.split()


def normalised(words: list[str]) -> list[str]:
    """Lowercase; punctuation becomes a word break (so word-word and word - word
    both give two words); empty pieces dropped."""
    out = []
    for w in words:
        out.extend("".join(" " if c in PUNCT else c for c in w.lower()).split())
    return out


def score_pair(ref_text: str, hyp_text: str) -> dict:
    ref, hyp = as_printed(ref_text), as_printed(hyp_text)
    n_ill = ref.count(ILLEGIBLE)
    ref, hyp = drop_illegible(ref, hyp)
    row = {"illegible": n_ill}
    for tag, r, h in (("printed", ref, hyp), ("norm", normalised(ref), normalised(hyp))):
        rc, hc = " ".join(r), " ".join(h)
        row[f"{tag}_ref_words"] = len(r)
        row[f"{tag}_word_edits"] = levenshtein(r, h)
        row[f"{tag}_ref_chars"] = len(rc)
        row[f"{tag}_char_edits"] = levenshtein(rc, hc)
    return row


# ---------------------------------------------------------------- tests
def self_test() -> None:
    assert levenshtein("kitten", "sitting") == 3
    assert levenshtein("", "abc") == 3 and levenshtein("abc", "") == 3
    assert levenshtein("same", "same") == 0
    assert levenshtein("flaw", "lawn") == 2
    assert levenshtein("the cat sat".split(), "the bat sat on".split()) == 2
    assert levenshtein(["a", ILLEGIBLE, "c"], ["a", "zzz", "c"], wild=ILLEGIBLE) == 0
    assert drop_illegible(["a", ILLEGIBLE, "c"], ["a", "x", "c"]) == (["a", "c"], ["a", "c"])
    assert drop_illegible(["a", ILLEGIBLE, "c"], ["a", "c"]) == (["a", "c"], ["a", "c"])
    assert levenshtein(["a", ILLEGIBLE, "c"], ["a", "c"], wild=ILLEGIBLE) == 0
    assert drop_illegible([ILLEGIBLE], []) == ([], [])
    assert as_printed("\u201cHe\u201d said\u2014no --  yes") == ['"He"', "said-no-yes"]
    assert as_printed("word \u2014 word") == as_printed("word--word") == as_printed("word-word")
    assert as_printed("will be :-  1st") == as_printed("will be:-1st") == ["will", "be:-1st"]
    assert normalised(["The", "cat,", "-", "SAT."]) == ["the", "cat", "sat"]
    assert normalised(["merchant-ships"]) == normalised(["merchant", "-", "ships"]) == ["merchant", "ships"]
    s = score_pair("And then\u2014  so it was ; done", "And then-so it was; done")
    assert s["printed_char_edits"] == 0 and s["norm_word_edits"] == 0
    s = score_pair("1st, The raising", "Ist, The raising")
    assert s["printed_char_edits"] == 1 and s["printed_word_edits"] == 1
    s = score_pair("Hello, world.", "hello world")
    assert s["printed_word_edits"] == 2 and s["norm_word_edits"] == 0 and s["norm_char_edits"] == 0
    s = score_pair("a [?] c", "a b c")
    assert s["illegible"] == 1 and s["printed_word_edits"] == 0 and s["printed_ref_words"] == 2
    print("all self-tests passed")


# ---------------------------------------------------------------- scoring
def rate(rows, tag, unit) -> str:
    edits = sum(r[f"{tag}_{unit}_edits"] for r in rows)
    total = sum(r[f"{tag}_ref_{unit}s"] for r in rows)
    return f"{100 * edits / total:.2f}%" if total else "n/a"


def main() -> None:
    sheet = {r["sample_id"]: r for r in csv.DictReader(open(SHEET, encoding="utf-8"))}
    ocr = {r["sample_id"]: r for r in csv.DictReader(open(OCR_TEXT, encoding="utf-8"))}
    rows, missing = [], []
    for sid, meta in sheet.items():
        path = TRANS_DIR / f"{sid}.txt"
        ref = path.read_text(encoding="utf-8").strip() if path.exists() else ""
        if not ref:
            missing.append(sid)
            continue
        year = re.search(r"(18\d\d)", meta["volume"]).group(1)
        for hyp in HYPS:
            rows.append({"sample_id": sid, "layout": meta["layout"], "volume": meta["volume"],
                         "year": year, "pdf_page": meta["pdf_page"], "hypothesis": hyp,
                         **score_pair(ref, ocr[sid][hyp])})
    if not rows:
        print(f"no transcriptions yet ({len(missing)} empty)")
        return

    for r in rows:
        for tag in ("printed", "norm"):
            r[f"{tag}_cer"] = round(r[f"{tag}_char_edits"] / max(r[f"{tag}_ref_chars"], 1), 4)
            r[f"{tag}_wer"] = round(r[f"{tag}_word_edits"] / max(r[f"{tag}_ref_words"], 1), 4)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def table(group_key) -> list[str]:
        groups = defaultdict(list)
        for r in rows:
            groups[(group_key(r), r["hypothesis"])].append(r)
        out = ["| group | text | boxes | ref words | CER printed | WER printed | CER norm | WER norm |",
               "|---|---|---|---|---|---|---|---|"]
        for (g, hyp), rs in sorted(groups.items()):
            out.append(f"| {g} | {hyp} | {len(rs)} | {sum(r['printed_ref_words'] for r in rs)} | "
                       f"{rate(rs, 'printed', 'char')} | {rate(rs, 'printed', 'word')} | "
                       f"{rate(rs, 'norm', 'char')} | {rate(rs, 'norm', 'word')} |")
        return out

    raw = sorted((r for r in rows if r["hypothesis"] == "raw_ocr"),
                 key=lambda r: r["norm_cer"], reverse=True)
    md = ["# OCR evaluation: Document AI vs blind transcription", "",
          f"Boxes scored: {len(rows) // 2} of {len(sheet)}"
          + (f" (still empty: {', '.join(missing)})" if missing else ""), "",
          "Rates are micro-averaged (total edits / total reference length).",
          f"Illegible words ([?]) left out: {sum(r['illegible'] for r in raw)}", "",
          "## Overall", *table(lambda r: "all"), "",
          "## By layout", *table(lambda r: r["layout"]), "",
          "## By year", *table(lambda r: r["year"]), "",
          "## Worst 10 boxes (raw OCR, normalised CER)",
          "| sample | volume | pdf page | CER norm | WER norm | CER printed |", "|---|---|---|---|---|---|",
          *[f"| {r['sample_id']} | {r['volume']} | {r['pdf_page']} | {r['norm_cer']:.2%} | "
            f"{r['norm_wer']:.2%} | {r['printed_cer']:.2%} |" for r in raw[:10]]]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    self_test()
    if not a.test:
        main()
