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
OUT_ERRORS = HERE / "ocr_word_errors.csv"
CATEGORIES = HERE / "ocr_error_categories.csv"   # hand-assigned, checked against the crops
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
ILL_TOKEN = "\ue000"   # private-use stand-in for [?] while spacing is fixed


def as_printed(text: str) -> list[str]:
    """Tokens as printed: words and single punctuation marks, each its own token.
    Keyboard-level clean-up first (NFC, curly quotes/dashes to ASCII, '--' to '-').
    Because every punctuation mark is a separate token, spacing around punctuation
    can never count as an error (`be :-` = `be:-`, `" A` = `"A`, `word - word` =
    `word-word`). Apostrophes inside a word stay in it (don't, slumb'ring).
    Spelling, capitals and punctuation are kept; printed WER counts a wrong,
    missing or extra punctuation mark as one token error."""
    t = unicodedata.normalize("NFC", text).translate(QUOTES)
    t = t.replace(ILLEGIBLE, ILL_TOKEN)
    t = re.sub(r"-{2,}", "-", t)
    toks = re.findall(r"\w+(?:'\w+)*|[^\w\s]", t)
    return [ILLEGIBLE if w == ILL_TOKEN else w for w in toks]


def normalised(words: list[str]) -> list[str]:
    """Lowercase; punctuation marks dropped and apostrophes inside words become a
    word break (don't -> don t), as before; empty pieces dropped."""
    out = []
    for w in words:
        out.extend("".join(" " if c in PUNCT else c for c in w.lower()).split())
    return out


def join_tokens(tokens: list[str]) -> str:
    """Tokens back to one string for CER: a space only between two words, so a
    punctuation mark costs one character whether or not it was spaced."""
    out = ""
    for k, w in enumerate(tokens):
        if k and re.match(r"\w", w) and re.match(r"\w", tokens[k - 1][-1]):
            out += " "
        out += w
    return out


def word_diffs(ref_text: str, hyp_text: str) -> list[tuple[str, str]]:
    """Every token difference as (gold, ocr); '' stands for a missing token."""
    ref, hyp = drop_illegible(as_printed(ref_text), as_printed(hyp_text))
    out = []
    for i, j in align_words(ref, hyp):
        g = ref[i] if i is not None else ""
        o = hyp[j] if j is not None else ""
        if g != o:
            out.append((g, o))
    return out


def error_table(sheet, ocr, refs) -> tuple[list[str], list[dict]]:
    """Classify each token difference with ocr_error_categories.csv. A pipeline
    difference that the raw OCR also has gets the raw category; the pipeline's
    surplus gets a 'Pipeline:' category."""
    from collections import Counter
    cats = defaultdict(list)
    if CATEGORIES.exists():
        for r in csv.DictReader(open(CATEGORIES, encoding="utf-8")):
            key = (r["sample_id"], r["gold"].replace("\u2205", ""), r["ocr"].replace("\u2205", ""))
            cats[key].append(r["category"])

    def pick(key, pipeline_first):
        options = cats.get(key, [])
        pref = [c for c in options if c.startswith("Pipeline:") == pipeline_first]
        return (pref or options or ["UNCLASSIFIED"])[0]

    out_rows, counts = [], defaultdict(lambda: [0, 0])
    for sid, ref in refs.items():
        raw = word_diffs(ref, ocr[sid]["raw_ocr"])
        pipe = Counter(word_diffs(ref, ocr[sid]["pipeline_text"]))
        for g, o in raw:
            c = pick((sid, g, o), False)
            counts[c][0] += 1
            out_rows.append({"sample_id": sid, "hypothesis": "raw_ocr", "gold": g, "ocr": o, "category": c})
        shared = Counter(raw) & pipe
        for (g, o), n in pipe.items():
            for k in range(n):
                c = pick((sid, g, o), k >= shared[(g, o)])
                counts[c][1] += 1
                out_rows.append({"sample_id": sid, "hypothesis": "pipeline_text", "gold": g, "ocr": o,
                                 "category": c})
    tot = [sum(v[0] for v in counts.values()), sum(v[1] for v in counts.values())]
    md = ["| error type | raw OCR | pipeline text | share of raw |", "|---|---|---|---|"]
    for c, (a, b) in sorted(counts.items(), key=lambda kv: (kv[0].startswith("Pipeline:"), -kv[1][0], -kv[1][1])):
        md.append(f"| {c} | {a} | {b} | {a / tot[0]:.0%} |" if tot[0] else f"| {c} | {a} | {b} | |")
    md.append(f"| **total** | **{tot[0]}** | **{tot[1]}** | |")
    return md, out_rows


def score_pair(ref_text: str, hyp_text: str) -> dict:
    ref, hyp = as_printed(ref_text), as_printed(hyp_text)
    n_ill = ref.count(ILLEGIBLE)
    ref, hyp = drop_illegible(ref, hyp)
    row = {"illegible": n_ill}
    for tag, r, h in (("printed", ref, hyp), ("norm", normalised(ref), normalised(hyp))):
        rc, hc = join_tokens(r), join_tokens(h)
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
    assert as_printed("\u201cHe\u201d said\u2014no --  yes") == ['"', 'He', '"', 'said', '-', 'no', '-', 'yes']
    assert as_printed("word \u2014 word") == as_printed("word--word") == as_printed("word-word")
    assert as_printed("will be :-  1st") == as_printed("will be:-1st") == ["will", "be", ":", "-", "1st"]
    assert as_printed('\u201c A lady ( so ) ;') == as_printed('"A lady (so);')
    assert as_printed("said, \u2018 but I") == as_printed("said,'but I") == ["said", ",", "'", "but", "I"]
    assert join_tokens(as_printed('he said , " no - way . "')) == 'he said,"no-way."'
    assert as_printed("don't slumb'ring") == ["don't", "slumb'ring"]
    assert as_printed("so, [?] it") == ["so", ",", ILLEGIBLE, "it"]
    assert normalised(["The", "cat,", "-", "SAT."]) == ["the", "cat", "sat"]
    assert normalised(["merchant-ships"]) == normalised(["merchant", "-", "ships"]) == ["merchant", "ships"]
    s = score_pair("And then\u2014  so it was ; done", "And then-so it was; done")
    assert s["printed_char_edits"] == 0 and s["norm_word_edits"] == 0
    s = score_pair("1st, The raising", "Ist, The raising")
    assert s["printed_char_edits"] == 1 and s["printed_word_edits"] == 1
    s = score_pair("Hello, world.", "hello world")
    assert s["printed_word_edits"] == 3 and s["norm_word_edits"] == 0 and s["norm_char_edits"] == 0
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
    rows, missing, refs = [], [], {}
    for sid, meta in sheet.items():
        path = TRANS_DIR / f"{sid}.txt"
        ref = path.read_text(encoding="utf-8").strip() if path.exists() else ""
        if not ref:
            missing.append(sid)
            continue
        refs[sid] = ref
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

    def table(group_key, subset=None) -> list[str]:
        groups = defaultdict(list)
        for r in (rows if subset is None else subset):
            groups[(group_key(r), r["hypothesis"])].append(r)
        out = ["| group | text | boxes | ref words | CER printed | WER printed | CER norm | WER norm |",
               "|---|---|---|---|---|---|---|---|"]
        for (g, hyp), rs in sorted(groups.items()):
            out.append(f"| {g} | {hyp} | {len(rs)} | {sum(r['norm_ref_words'] for r in rs)} | "
                       f"{rate(rs, 'printed', 'char')} | {rate(rs, 'printed', 'word')} | "
                       f"{rate(rs, 'norm', 'char')} | {rate(rs, 'norm', 'word')} |")
        return out

    err_md, err_rows = error_table(sheet, ocr, refs)
    with open(OUT_ERRORS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["sample_id", "hypothesis", "gold", "ocr", "category"])
        w.writeheader()
        w.writerows(err_rows)

    raw = sorted((r for r in rows if r["hypothesis"] == "raw_ocr"),
                 key=lambda r: r["norm_cer"], reverse=True)
    md = ["# OCR evaluation: Document AI vs blind transcription", "",
          f"Boxes scored: {len(rows) // 2} of {len(sheet)}"
          + (f" (still empty: {', '.join(missing)})" if missing else ""), "",
          "Rates are micro-averaged (total edits / total reference length).",
          f"Illegible words ([?]) left out: {sum(r['illegible'] for r in raw)}", "",
          "## How to read the tables", "",
          "- **raw_ocr**: Document AI's own words inside the box. Measures OCR accuracy.",
          "- **pipeline_text**: the v8 region text, i.e. what the articles contain. Adds the "
          "pipeline's own effects (words assigned to another region, lines joined in, broken words).",
          "- **CER / WER**: character / word error rate = edits (insertions + deletions + "
          "substitutions) needed to turn the gold into the OCR, divided by the gold's length.",
          "- **printed**: capitals and punctuation count; each punctuation mark is its own token, "
          "so spacing around punctuation never counts.",
          "- **norm** (main figure): lowercased, punctuation removed. What word-based analysis sees.",
          "- **ref words**: words in the gold (normalised count).", "",
          "## Overall", *table(lambda r: "all"), "",
          "## Overall without ocr_05",
          "ocr_05 is a tilted Penny 1843 page: 11 line-start words fall outside the box "
          "(a region-boundary loss, not a misreading).", "",
          *table(lambda r: "all but ocr_05", [r for r in rows if r["sample_id"] != "ocr_05"]), "",
          "## By layout", *table(lambda r: r["layout"]), "",
          "## By year", *table(lambda r: r["year"]), "",
          "## What the remaining errors are (printed tokens)",
          "Every token difference, classified by hand against the crops "
          "(`ocr_error_categories.csv`; full list in `ocr_word_errors.csv`). "
          "Dash and punctuation rows do not affect the normalised rates.", "",
          *err_md, "",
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
