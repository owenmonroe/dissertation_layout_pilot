"""Draw the OCR evaluation sample: 40 text boxes from the held-out test volumes.

Part A of the OCR evaluation (ocr_evaluation_guide.md): Owen transcribes each
sampled box from its image; score_ocr.py compares the transcriptions with
Document AI's words.

The sample is seeded, so it can be drawn again exactly:
  - 10 boxes from each of four layouts: Penny, Saturday, Chambers 1832-1843
    and Chambers 1844 (new series);
  - spread evenly over each layout's held-out test volumes (v2-v8 tests):
    2 boxes from each of five volumes, or 10 from the one Chambers 1844 test;
  - drawn from the frozen v8 output: YOLO "plain text" boxes the pipeline
    kept as text, of 30-300 words (Document AI's count), on pages that are
    not repeat scans.

Writes, in this folder:
  - crops/ocr_NN.jpg: the box (red frame) with a little of the page around it;
  - transcriptions/ocr_NN.txt: empty, for the transcription;
  - ocr_sample_sheet.csv: one row per box (where it is), no OCR text;
  - ocr_sample_ocr_text.csv: the OCR of each box, raw and after the pipeline.
    Not to be opened until the transcriptions are done.

Refuses to overwrite an existing sheet (it may have notes) unless --force.

    python evaluation/evaluating_ocr/make_ocr_sample.py
"""

import argparse
import random
import sys
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pipeline" / "yolo_output_article_extraction"))
from layout import load_page  # noqa: E402
from magazine_rules_config import VOLUMES  # noqa: E402
from text import docai_tokens, group_lines, join_lines  # noqa: E402

VERSION = "v8"
SEED = 2026
LAYOUTS = {  # layout -> its held-out test volumes (v2, v3, v4, v5, v7 tests; v8 test)
    "penny": ["penny_1836", "penny_1838", "penny_1843", "penny_1844", "penny_1835"],
    "saturday": ["saturday_1840", "saturday_1834", "saturday_1843", "saturday_1837", "saturday_1838"],
    "chambers": ["chambers_1839", "chambers_1843", "chambers_1837", "chambers_1840", "chambers_1836"],
    "chambers_ns": ["chambers_1844_test"],
}
PER_LAYOUT = 10
MIN_WORDS, MAX_WORDS = 30, 300
MARGIN_PX = 60  # page shown around the box in the crop
FRAME_PX = 4


def raw_ocr(pg, box) -> str:
    """Document AI's words with their centre inside the box, in its own line
    and word order; line-end hyphens rejoined (as in the transcription rules)."""
    x1, y1, x2, y2 = box
    words = [t for t in docai_tokens(pg) if x1 <= t.cx <= x2 and y1 <= t.cy <= y2]
    return join_lines([l.text for l in group_lines(words)])


def draw(volume: str, page: int, box, out: Path) -> None:
    image = Path(VOLUMES[volume].images_dir) / f"{volume}_page_{page:03d}.png"
    with Image.open(image) as im:
        im = im.convert("RGB")
        x1, y1, x2, y2 = box
        crop = im.crop((max(0, x1 - MARGIN_PX), max(0, y1 - MARGIN_PX),
                        min(im.width, x2 + MARGIN_PX), min(im.height, y2 + MARGIN_PX)))
        ox, oy = max(0, x1 - MARGIN_PX), max(0, y1 - MARGIN_PX)
        ImageDraw.Draw(crop).rectangle((x1 - ox - FRAME_PX, y1 - oy - FRAME_PX, x2 - ox + FRAME_PX, y2 - oy + FRAME_PX),
                                       outline=(220, 0, 0), width=FRAME_PX)
        crop.save(out, quality=92)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    sheet_path = HERE / "ocr_sample_sheet.csv"
    if sheet_path.exists() and not args.force:
        sys.exit(f"{sheet_path} exists (it may hold notes); use --force to draw again")

    rng = random.Random(SEED)
    picked = []
    for layout, volumes in LAYOUTS.items():
        per_volume = PER_LAYOUT // len(volumes)
        for volume in volumes:
            out = ROOT / "output" / "article_extraction" / VERSION / volume
            regions = pd.read_csv(out / f"{volume}_regions.csv")
            pages = pd.read_csv(out / f"{volume}_pages.csv")
            repeats = set(pages.loc[pages.duplicate_of.notna(), "page"])
            ok = regions[(regions.role == "text") & (regions.yolo_type == "plain text")
                         & ~regions.page.isin(repeats)].copy()
            ok["n_words"] = ok.text.fillna("").str.split().str.len()
            ok = ok[ok.n_words.between(MIN_WORDS, MAX_WORDS)].sort_values("region_id")
            rows = ok.loc[rng.sample(list(ok.index), per_volume)]
            printed = pages.set_index("page").printed_page
            for _, r in rows.iterrows():
                picked.append({"layout": layout, "volume": volume, "magazine": r.magazine, "page": int(r.page),
                               "printed_page": printed.get(r.page), "region_id": r.region_id,
                               "column": r.column, "article_id": r.article_id,
                               "box": (r.x1, r.y1, r.x2, r.y2), "pipeline_text": r.text})

    (HERE / "crops").mkdir(exist_ok=True)
    (HERE / "transcriptions").mkdir(exist_ok=True)
    sheet, ocr = [], []
    for n, p in enumerate(picked, start=1):
        sid = f"ocr_{n:02d}"
        draw(p["volume"], p["page"], p["box"], HERE / "crops" / f"{sid}.jpg")
        txt = HERE / "transcriptions" / f"{sid}.txt"
        if not txt.exists():
            txt.write_text("")
        pg = load_page(p["volume"], p["page"])
        raw = raw_ocr(pg, p["box"])
        sheet.append({"sample_id": sid, "layout": p["layout"], "volume": p["volume"], "pdf_page": p["page"],
                      "printed_page": p["printed_page"], "column": p["column"], "region_id": p["region_id"],
                      "article_id": p["article_id"], "crop": f"crops/{sid}.jpg",
                      "transcription": f"transcriptions/{sid}.txt", "notes": ""})
        ocr.append({"sample_id": sid, "region_id": p["region_id"], "raw_words": len(raw.split()),
                    "raw_ocr": raw, "pipeline_text": p["pipeline_text"]})
    pd.DataFrame(sheet).to_csv(sheet_path, index=False)
    pd.DataFrame(ocr).to_csv(HERE / "ocr_sample_ocr_text.csv", index=False)
    words = sum(o["raw_words"] for o in ocr)
    print(f"{len(sheet)} boxes, {words} OCR words; sheet: {sheet_path.relative_to(ROOT)}")
    print(pd.DataFrame(sheet).groupby("layout").size().to_string())


if __name__ == "__main__":
    main()
