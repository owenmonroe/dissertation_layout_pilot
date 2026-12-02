"""Score the page-level issue rules against the masthead check sheet.

Each page of masthead_pages.pdf is read on its own (run_extraction.read_page):
issue start, issue number, date and the word SUPPLEMENT in the masthead or
running head. Nothing is taken from other pages, so the 8-page rhythm, numbers
filled from neighbouring issues and borrowed years are not tested here.

Expected values: masthead_check_sheet.csv (from the printed pages).
Output: masthead_check_results_<version>.csv, one row per page, and a summary.

    python build_texts/v7_masthead_check/score_mastheads.py [label]
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pipeline" / "yolo_output_article_extraction"))
from articles import HEAD_BAND, SUPPLEMENT_MARK  # noqa: E402
from run_extraction import PIPELINE_VERSION, read_page  # noqa: E402

VOLUME = {"chambers": "masthead_chambers", "penny": "masthead_penny", "saturday": "masthead_saturday"}


def supplement_word(pg) -> bool:
    """The page-level half of articles.supplement_issue: SUPPLEMENT in the
    masthead or the running head."""
    return any(r.text and SUPPLEMENT_MARK.search(r.text) and (
        r.role == "masthead" or (r.role == "furniture" and r.y2 < HEAD_BAND * pg.height))
        for r in pg.regions)


def date_result(expected: str, read) -> str:
    read = read if isinstance(read, str) else ""
    if not expected:
        return "none expected" if not read else "extra"
    if not read:
        return "missed"
    if read == expected:
        return "ok"
    # "01-07" read where "01-07-1837" is expected: right, year not on this page
    if expected.startswith(read) and len(read) == 5:
        return "ok, no year"
    return "wrong"


def main():
    sheet = pd.read_csv(HERE / "masthead_check_sheet.csv", keep_default_na=False, dtype=str)
    rows = []
    for s in sheet.itertuples():
        pg, row = read_page(VOLUME[s.magazine], int(s.pdf_page))
        start, number = bool(row["issue_start"]), row["issue_no"]
        number = "" if number is None else str(int(number)) if str(number).isdigit() else str(number)
        supp = supplement_word(pg)
        rows.append({
            "order": int(s.order), "pdf_page": int(s.pdf_page), "magazine": s.magazine,
            "page_kind": s.page_kind, "seen_before": s.seen_before,
            "expected_issue_start": s.expected_issue_start == "1", "read_issue_start": start,
            "start_ok": start == (s.expected_issue_start == "1"),
            "expected_issue_no": s.expected_issue_no, "read_issue_no": number,
            "number_ok": (number == s.expected_issue_no) if s.expected_issue_no else None,
            "expected_date": s.expected_date, "read_date": row["issue_date"] or "",
            "date_result": date_result(s.expected_date, row["issue_date"]),
            "expected_supplement_word": s.expected_supplement_word == "1", "read_supplement_word": supp,
            "supplement_ok": supp == (s.expected_supplement_word == "1"),
            "issue_evidence": getattr(pg, "issue_evidence", "") or "",
            "masthead_text": row["masthead_text"] or "",
            "note": s.note,
        })
    out = pd.DataFrame(rows)
    label = sys.argv[1] if len(sys.argv) > 1 else PIPELINE_VERSION
    path = HERE / f"masthead_check_results_{label}.csv"
    out.to_csv(path, index=False)

    def share(ok):
        ok = ok.dropna()
        return f"{int(ok.sum())}/{len(ok)}"

    starts = out[out.expected_issue_start]
    print(f"{label}; {len(out)} pages ({path.name})\n")
    print(f"{'':10} {'start':>8} {'number':>8} {'date ok':>8} {'no year':>8} {'supplement':>11}")
    for mag, g in [("all", out)] + list(out.groupby("magazine")):
        dated = g[g.expected_date != ""]
        print(f"{mag:10} {share(g.start_ok):>8} {share(g.number_ok):>8} "
              f"{int((dated.date_result == 'ok').sum())}/{len(dated)}".ljust(37)
              + f"{int((dated.date_result == 'ok, no year').sum()):>8} {share(g.supplement_ok):>11}")
    print(f"\nIssue starts found: {int(starts.read_issue_start.sum())}/{len(starts)}; "
          f"false starts on inner pages: {int((~out.expected_issue_start & out.read_issue_start).sum())}")
    print("Dates:", out.date_result.value_counts().to_dict())


if __name__ == "__main__":
    main()
