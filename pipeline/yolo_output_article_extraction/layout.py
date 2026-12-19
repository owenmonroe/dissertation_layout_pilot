"""Page layout from DocLayout-YOLO output.

Loads one page's YOLO boxes, removes overlapping duplicates, gives every box a
role (title / text / figure / caption / masthead / furniture), assigns it to a
text column, and puts the content boxes in reading order:

  - the page is cut into horizontal bands at boxes that span columns (e.g. an
    illustration across both columns);
  - within a band, left column top-to-bottom, then the next column, and so on;
  - a spanning box is read between the band above it and the band below it.

Box indexes are the YOLO JSON "regions" positions, i.e. the #N on the eval
images in evaluation/evaluating_layout_detection/boxing_output_for_eval/<mag>_yolo_eval/.
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from magazine_rules_config import VOLUMES, magazine_rules

REPO_ROOT = Path(__file__).resolve().parents[2]

# Drop a box when at least this share of it is covered by higher-scoring boxes
# (YOLO duplicates, and low-score boxes stretched over several real ones).
OVERLAP_DROP = 0.8
# A box spans columns when it covers at least this share of 2+ columns' width.
SPAN_SHARE = 0.2
# Issue-start pages carry masthead wording in this top share of the page
# (Chambers' masthead image alone fills the top fifth) ...
ISSUE_MARK_TOP = 0.35
ISSUE_MARKS = re.compile(
    r"published every|(?-i:PRICE\W*(?:ON\s+)?(?:ONE|TWO|THREE|A)\b)|^\W*(?:n[º°o]|№|number)\W{0,2}\d"
    r"|under the direction"
    r"|society for the diffusion", re.I)
# ... or the magazine's name (magazine_rules_config.py) in large type, taller than this;
# the running header with the same name is small and is YOLO furniture anyway.
NAME_MIN_PX = 70
# Masthead lines are short; a longer box near the top is article text.
MASTHEAD_MAX_WORDS = 40
# Masthead wording shared by all magazines, for reading down the masthead;
# each magazine adds its own (magazine_rules_config.py). "Supplement": a
# monthly supplement's masthead opens "MONTHLY SUPPLEMENT OF" (v4).
MASTHEAD_WORDS = re.compile(
    ISSUE_MARKS.pattern + r"|\bprice\b|magazine|journal|\bsupplement\b"
    r"|january|february|march|april|may|june|july|august|september|october|november"
    r"|december|\b1[78]\d\d\b", re.I)
# The masthead's row of short lines (number, date, price) sits side by side
# across the columns, so one line can be lower than the first article's title:
# these keep counting as masthead past the end of the walk down the page.
MASTHEAD_ROW = re.compile(r"^\W*(?:n[º°o]\.?|№|number)\s*\d|^\W*(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day,"
                          r"|price\b)", re.I)
MASTHEAD_ROW_WORDS = 12
# A figure this near the top of an issue-start page is part of the masthead,
# unless it is taller than this share of the page: a full-page illustration
# whose box has swallowed the masthead lines.
MASTHEAD_FIGURE_TOP = 0.12
MASTHEAD_FIGURE_MAX_HEIGHT = 0.3
# Masthead ends at the first full paragraph (taller than this).
MIN_PARAGRAPH_PX = 120

YOLO_ROLES = {
    "title": "title",
    "plain text": "text",
    "abandon": "furniture",
    "figure": "figure",
    "figure_caption": "caption",
    "table_caption": "caption",
    "table_footnote": "caption",
    "formula_caption": "caption",
}
CONTENT_ROLES = {"title", "text", "figure", "caption"}


@dataclass
class Region:
    magazine: str
    page: int
    index: int
    yolo_type: str
    score: float
    bbox: tuple
    role: str = ""
    column: int | None = None  # 1-based; None = spans columns
    band: int = 0
    order: int | None = None  # reading order among content boxes, 1-based
    lines: list = field(default_factory=list)
    text: str = ""
    caption: str = ""
    note: str = ""
    # Front / back matter cut out of this box's text (v2): a bracketed source
    # opening the first paragraph, a sign-off closing the last. The rest of the
    # text is the article body.
    front_text: str = ""
    back_text: str = ""
    rule_above: bool = False  # a printed item rule just above (rules.py)
    rule_below: bool = False
    under_rule: bool = False  # a printed rule just above: what a footnote sits under

    @property
    def body(self) -> str:
        body = self.text
        if self.front_text and body.startswith(self.front_text):
            body = body[len(self.front_text):]
        if self.back_text and body.rstrip().endswith(self.back_text):
            body = body.rstrip()[:-len(self.back_text)]
        return body.strip().rstrip("—–- ").strip()

    @property
    def region_id(self) -> str:
        return f"{self.magazine}_p{self.page:03d}_r{self.index:02d}"

    @property
    def x1(self): return self.bbox[0]
    @property
    def y1(self): return self.bbox[1]
    @property
    def x2(self): return self.bbox[2]
    @property
    def y2(self): return self.bbox[3]
    @property
    def cx(self): return (self.x1 + self.x2) / 2
    @property
    def cy(self): return (self.y1 + self.y2) / 2
    @property
    def area(self): return max(self.x2 - self.x1, 0) * max(self.y2 - self.y1, 0)


@dataclass
class Page:
    magazine: str
    page: int
    image_path: Path
    width: int
    height: int
    regions: list
    issue_start: bool = False
    issue_evidence: str = ""  # what marked the issue start: masthead wording, name, foot number, rhythm
    foot_issue_no: int | None = None  # "No. 692." printed at the page foot (v5)
    text_left: float = 0
    text_right: float = 0

    @property
    def ordered(self) -> list:
        return sorted((r for r in self.regions if r.order), key=lambda r: r.order)


def intersection(a: Region, b: Region) -> float:
    w = min(a.x2, b.x2) - max(a.x1, b.x1)
    h = min(a.y2, b.y2) - max(a.y1, b.y1)
    return w * h if w > 0 and h > 0 else 0


def yolo_json_path(magazine: str, page: int) -> Path:
    return (REPO_ROOT / VOLUMES[magazine].model_output_dir / f"{magazine}_yolo" / f"json_bounding_{magazine}_yolo"
            / f"{magazine}_page_{page:03d}_doclayoutyolo.json")


def load_page(magazine: str, page: int) -> Page:
    from PIL import Image

    data = json.loads(yolo_json_path(magazine, page).read_text())
    image_path = Path(data["page_image"])
    with Image.open(image_path) as im:
        width, height = im.size
    regions = [
        Region(magazine, page, i, r["type"], r["score"], tuple(r["bbox"]))
        for i, r in enumerate(data["regions"])
    ]
    pg = Page(magazine, page, image_path, width, height, regions)
    drop_overlaps(pg)
    assign_roles(pg)
    assign_columns(pg)
    mark_masthead(pg)
    return pg


def drop_overlaps(pg: Page) -> None:
    kept = []
    for r in sorted(pg.regions, key=lambda r: -r.score):
        covering = [k for k in kept if intersection(r, k)]
        covered = sum(intersection(r, k) for k in covering) / r.area if r.area else 1
        if covered >= OVERLAP_DROP:
            r.role = "dropped"
            r.note = "covered by " + ", ".join(f"#{k.index}" for k in covering)
        else:
            kept.append(r)


def assign_roles(pg: Page) -> None:
    for r in pg.regions:
        if r.role != "dropped":
            r.role = YOLO_ROLES.get(r.yolo_type, "text")


def assign_columns(pg: Page) -> None:
    text = [r for r in pg.regions if r.role == "text"] or \
           [r for r in pg.regions if r.role in CONTENT_ROLES]
    if not text:
        return
    pg.text_left = min(r.x1 for r in text)
    pg.text_right = max(r.x2 for r in text)
    for r in pg.regions:
        if r.role in CONTENT_ROLES:
            r.column = column_of(pg, r.x1, r.x2)


def column_width(pg: Page) -> float:
    return (pg.text_right - pg.text_left) / magazine_rules(pg.magazine).columns


def column_of(pg: Page, x1: float, x2: float) -> int | None:
    """1-based column a span x1..x2 sits in, or None if it spans columns."""
    col_w = column_width(pg)
    overlaps = []
    for c in range(magazine_rules(pg.magazine).columns):
        left = pg.text_left + c * col_w
        overlaps.append(max(0, min(x2, left + col_w) - max(x1, left)))
    if sum(o >= SPAN_SHARE * col_w for o in overlaps) >= 2:
        return None
    return overlaps.index(max(overlaps)) + 1


def named_masthead(pg: Page, r: Region, magazine) -> bool:
    """The magazine's name in large type. In a picture box it must be a
    masthead-sized picture or carry other masthead wording: a tall picture
    can swallow the running head ("THE PENNY MAGAZINE.", Penny 1844 p9) (v6)."""
    if not (magazine.name.search(r.text) and r.y2 - r.y1 >= NAME_MIN_PX):
        return False
    if r.role != "figure" or r.y2 - r.y1 < MASTHEAD_FIGURE_MAX_HEIGHT * pg.height:
        return True
    return bool(magazine.masthead_words.search(magazine.name.sub("", r.text)))


def mark_masthead(pg: Page, unboxed: list = ()) -> None:
    """On an issue's first page, the boxes at the top before the first article.

    Needs box text, so it runs after OCR. An issue starts on a page whose top
    has masthead wording ("PUBLISHED EVERY SATURDAY", "PRICE ONE PENNY",
    "Nº 1.") or the magazine's name in large type. Reading down from the top,
    boxes are masthead while they hold masthead wording, short bits with no
    real word ("OF THE", "1.]"), or a figure right at the top (a masthead
    image), until the first title or text that belongs to an article (any
    other title, or a full paragraph). A figure further down is the issue's
    opening illustration: kept, and the walk carries on past it, since its
    box can start above the last masthead line.

    Masthead wording in a line YOLO drew no box for (unboxed: Document AI
    lines outside every box) also marks the start (v8): Chambers 1844's
    "No. 23. NEW SERIES." has no box.
    """
    content = [r for r in pg.regions if r.role in CONTENT_ROLES]
    top = [r for r in content if r.y1 < ISSUE_MARK_TOP * pg.height
           and len(r.text.split()) <= MASTHEAD_MAX_WORDS]
    # A picture box YOLO drew over the masthead and the picture under it holds
    # mostly OCR noise from the engraving, so its length proves nothing (v6):
    # Saturday 1837's run to 50-60 words.
    pictures = [r for r in content if r.role == "figure" and r.y1 < ISSUE_MARK_TOP * pg.height]
    magazine = magazine_rules(pg.magazine)

    def numbered_masthead(r):  # "No 292." + "ONE PENNY."
        return magazine.issue_number and magazine.issue_number.search(r.text) \
            and magazine.masthead_words.search(r.text)

    # YOLO sometimes boxes the whole masthead as page furniture (v7): Saturday
    # 1844 Nos. 739 and 791, "... KNOWLEDGE ... PRICE N° 739. JANUARY ...".
    banners = [r for r in pg.regions if r.role == "furniture" and r.text
               and r.y1 < ISSUE_MARK_TOP * pg.height and numbered_masthead(r)]
    unboxed_marks = [l for l in unboxed if l.bbox[1] < ISSUE_MARK_TOP * pg.height
                     and ISSUE_MARKS.search(l.text)]
    marks = any(ISSUE_MARKS.search(r.text) for r in top + pictures) \
        or any(numbered_masthead(r) for r in pictures) or bool(banners) or bool(unboxed_marks)
    pg.issue_start = marks or any(named_masthead(pg, r, magazine) for r in top)
    pg.issue_evidence = "masthead wording" if marks else ("magazine name" if pg.issue_start else "")
    if not pg.issue_start:
        return
    for r in banners:
        r.role = "masthead"
    for r in sorted(content, key=lambda r: r.y1):
        # The masthead is at the top: below that the walk is past an opening
        # picture, into its caption and the article (v7: Penny No. 306).
        if r.y1 >= ISSUE_MARK_TOP * pg.height:
            break
        if r.role == "figure":
            if r.y1 < MASTHEAD_FIGURE_TOP * pg.height \
                    and r.y2 - r.y1 < MASTHEAD_FIGURE_MAX_HEIGHT * pg.height:
                r.role = "masthead"
            continue
        no_real_word = not re.search(r"[A-Za-z]{4,}", r.text)
        is_masthead = ISSUE_MARKS.search(r.text) or no_real_word or (
            (MASTHEAD_WORDS.search(r.text) or magazine.masthead_words.search(r.text))
            and not (r.role == "text" and r.y2 - r.y1 >= MIN_PARAGRAPH_PX))
        if not is_masthead:
            break
        r.role = "masthead"
    for r in content:
        if r.role != "masthead" and r.role != "figure" and r.y1 < ISSUE_MARK_TOP * pg.height \
                and len(r.text.split()) <= MASTHEAD_ROW_WORDS and MASTHEAD_ROW.search(r.text):
            r.role = "masthead"


# From 1841 the Penny prints its masthead only on a volume's first issue; every
# issue's first page carries its number at the foot instead ("No. 692.") (v5).
FOOT_ISSUE = re.compile(r"(?:^|\s)N[oº°]\.?\s*(\d{2,4})\.?\s*$")
FOOT_ISSUE_BELOW = 0.85  # share of page height


def mark_foot_issue(pg: Page) -> None:
    """An issue number alone at the foot of the page ("No. 692."), as its own
    box or as the last words OCR joined onto the column's last line, marks
    the first page of an issue and gives its number. Taken out of the text."""
    for r in pg.regions:
        if r.role not in CONTENT_ROLES | {"furniture"} or not r.text:
            continue
        last = r.lines[-1] if r.lines else None
        if r.y1 > FOOT_ISSUE_BELOW * pg.height and len(r.text.split()) <= 3:
            m = FOOT_ISSUE.search(r.text.strip())
            if m and m.start() == 0:
                pg.foot_issue_no, pg.issue_start = int(m.group(1)), True
                pg.issue_evidence = "issue number at the foot"
                r.role, r.note = "furniture", "issue number at the page foot: issue starts here"
                return
        elif r.role == "text" and last is not None and last.bbox[1] > FOOT_ISSUE_BELOW * pg.height:
            m = FOOT_ISSUE.search(last.text.strip())
            if m:
                pg.foot_issue_no, pg.issue_start = int(m.group(1)), True
                pg.issue_evidence = "issue number at the foot"
                last.text = last.text.strip()[:m.start()].rstrip()
                from text import join_lines
                r.text = join_lines([l.text for l in r.lines if l.text])
                r.lines = [l for l in r.lines if l.text]
                r.note = (r.note + "; " if r.note else "") + f"issue number No. {m.group(1)} at the page foot taken out"
                return


def picture_masthead_lines(pg: Page) -> list:
    """On an issue's first page, the masthead lines YOLO took into a picture
    box with the picture under it (Saturday 1834-1840): from the top of the
    box down to the last line with masthead wording, so the record of each
    masthead (e.g. Saturday dropping "UNDER THE DIRECTION OF THE COMMITTEE ...
    SOCIETY FOR PROMOTING CHRISTIAN KNOWLEDGE" from 21 January 1837) keeps
    them (v6). The picture's OCR noise below is left out."""
    if not pg.issue_start:
        return []
    magazine = magazine_rules(pg.magazine)
    out = []
    for r in pg.regions:
        if r.role != "figure" or r.y1 >= ISSUE_MARK_TOP * pg.height or not r.lines:
            continue
        lines = sorted((l for l in r.lines if l.cy < ISSUE_MARK_TOP * pg.height), key=lambda l: l.cy)
        # The magazine's own issue-number form ("502.]") is masthead wording
        # too (v7 rule 1).
        wording = [i for i, l in enumerate(lines) if ISSUE_MARKS.search(l.text) or MASTHEAD_WORDS.search(l.text)
                   or magazine.masthead_words.search(l.text) or magazine.name.search(l.text)
                   or magazine.issue_number.search(l.text)]
        # The name alone is a running head swallowed by the picture ("THE PENNY
        # MAGAZINE.", Penny from 1841): furniture, not a masthead.
        if wording and any(ISSUE_MARKS.search(l.text) or magazine.masthead_words.search(l.text)
                           or magazine.issue_number.search(l.text) for l in lines):
            out += lines[:wording[-1] + 1]
    return out


def picture_masthead_text(pg: Page) -> str:
    return " | ".join(l.text for l in picture_masthead_lines(pg))


# A line box this many times taller than the masthead's usual line is
# lettering set round an emblem (Saturday's seal), not a row of type (v7 rule 2).
EMBLEM_LINE_HEIGHT = 1.8
# Lines whose centres are within this share of the usual line height of each
# other are one printed row (v7 rule 2).
ROW_TOLERANCE = 0.6


def masthead_rows(pg: Page) -> list[str]:
    """The masthead read as printed rows, left to right (v7 rule 2). OCR gives
    the pieces of a row split by an emblem in any order: Saturday's
    "Nº 290.  JANUARY  [seal]  7TH, 1837.  PRICE ONE PENNY" comes back as
    "7TH, 1837." before "JANUARY". Lines at the same height are put back in
    order; the emblem's own lettering (tall line boxes) is left out."""
    if not pg.issue_start:
        return []
    top = ISSUE_MARK_TOP * pg.height
    lines = [l for r in pg.regions if r.role == "masthead" for l in r.lines if l.cy < top]
    lines += picture_masthead_lines(pg)
    lines = [l for l in lines if l.text.strip()]
    if not lines:
        return []
    heights = sorted(l.bbox[3] - l.bbox[1] for l in lines)
    usual = heights[len(heights) // 2]
    lines = [l for l in lines if l.bbox[3] - l.bbox[1] <= EMBLEM_LINE_HEIGHT * usual]
    rows = []
    for l in sorted(lines, key=lambda l: l.cy):
        if rows and abs(l.cy - rows[-1][0].cy) <= ROW_TOLERANCE * usual:
            rows[-1].append(l)
        else:
            rows.append([l])
    return [" ".join(l.text.strip() for l in sorted(row, key=lambda l: l.bbox[0])) for row in rows]


def order_regions(pg: Page) -> None:
    content = [r for r in pg.regions if r.role in CONTENT_ROLES]
    spanning = sorted((r for r in content if r.column is None), key=lambda r: r.cy)
    for r in content:
        r.band = sum(s.cy < r.cy for s in spanning) if r.column else spanning.index(r)
    order = 1
    for band in range(len(spanning) + 1):
        for col in range(1, magazine_rules(pg.magazine).columns + 1):
            for r in sorted((r for r in content if r.column == col and r.band == band),
                            key=lambda r: r.cy):
                r.order, order = order, order + 1
        if band < len(spanning):
            spanning[band].order, order = order, order + 1
