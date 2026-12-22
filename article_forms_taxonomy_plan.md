# Idea: a taxonomy of article forms (after the full run)

An idea to work out, not a plan yet (Owen, 2026-12-22). A goal for the full
run's output.

## The idea

Articles in the three magazines take different forms. Some have a title,
an epigraph and a byline. Some have only a title, some only body text, some
a byline. Some are part of a series, with a series title and their own
subtitle. After the full run, build a **taxonomy of these forms**: which
forms exist, how common each is, and how that differs between magazines and
over the years.

Examples of forms to start from (Owen):
- title + epigraph + byline + body;
- title + body;
- body only (no title);
- byline + body;
- series heading + title (subtitle) + body;
- and others to be found in the output.

## Notes and suggestions (not decided)

- **Much of it can be read from the output.** The articles table already
  records most parts of an article's form:
  - title and where it came from (`title`, `title_source`);
  - `front_matter` (bylines, sources, epigraphs, headnotes before the text);
  - `back_matter` (sign-offs, sources, footnotes after it);
  - series (`series`, `series_part`, `part`);
  - continuations (`continued_from`, `to_be_continued`);
  - headings inside the article (`subsections`);
  - illustrations and tables (`n_figures`, `n_table`);
  - `article_type`.

  Each article's **form** could be written as a short signature of which
  parts it has (e.g. `title | front:byline | body | back:sign-off`). Counting
  the signatures shows the forms and how common each is. They can then be
  grouped into named forms by hand.
- **Front and back matter would need sub-types.** The pipeline puts a byline,
  an epigraph, a source line and a headnote all in `front_matter`, without
  saying which. A taxonomy needs that distinction: e.g. a small rule set
  (a quotation with an attribution = epigraph; "By …" = byline; "From …" =
  source), checked on a sample. The same goes for `back_matter`, which
  holds sign-offs and end sources (part of the form) together with
  footnotes (a feature): they must be told apart before forms are counted.
  The gold lists already mark footnotes separately, which helps.
- **Check it against the gold lists.** Owen's gold article lists already
  record front matter, back matter and series by hand for over 450 items
  (v2–v8 test lists).
  They show which forms the hand annotation finds, and how far the pipeline's
  forms can be trusted.
- **Allow for the pipeline's known limits** (`v8_rules_and_limits.md`
  section 4): front matter is sometimes left in the text (2 of 4 pieces in
  place in the v8 test), and headings inside articles sometimes split them.
  Some forms will be under- or over-counted, so their counts need a margin.
- **What it is for:** a picture of how each magazine presents its articles,
  and a variable for the analysis (do topics or juxtapositions differ by
  form?).

## Form vs feature (suggestion, not decided)

Two kinds of thing describe an article, and keeping them apart keeps the
taxonomy small and readable.

- **Form: how an article is framed and attributed.** It is set by the parts
  around the body: is there a title; what comes between the title and the
  text (a byline, an epigraph, a source line, a headnote); and how the
  article is attributed at its end (a sign-off, or a source line such as
  "—*Quarterly Review*"). A sign-off is a byline placed at the end, in back
  matter, so it is part of the form, not a feature (Owen, 2026-12-22). An
  article has exactly one form. Examples:
  - *titled:* title + body;
  - *titled with byline:* title + byline + body;
  - *titled, signed:* title + body + sign-off;
  - *titled with epigraph:* title + epigraph (+ byline) + body;
  - *extract with source:* title + body + source line (or source line first);
  - *untitled:* body only (fillers, short extracts);
  - *bylined or signed, untitled:* byline + body, or body + sign-off.
- **Feature: something an article of any form may also have.** It doesn't
  change how the article is framed. An article can have none, one or
  several. Examples:
  - part of a series (series heading, numbered part);
  - continued from, or to be continued in, another issue;
  - illustrated (figures, captions);
  - footnotes;
  - headings inside the article (sections);
  - a table.

**Why keep them apart.** If every feature made a new form, the forms would
multiply: titled + illustrated + footnoted + series part + continued is one
combination among dozens, and most would hold a handful of articles. With a
few forms and a list of features, each article is described by **one form
plus its features**, e.g. "titled, signed; features: series part,
illustrated". Then questions can be asked both ways: how common each form
is, and how features fall across forms ("are series pieces mostly titled
with bylines?", "which forms are illustrated?").

**The test for a borderline case:** does it frame or attribute the article,
at its start or its end (who wrote it, where it came from, what it is
called)? If yes, it is part of the form; if it could be added to or removed
from any form without changing that, it is a feature.
Where something sits is still Owen's call: e.g. a series heading above the
title could be treated as part of the form ("series heading + title"), as in
Owen's first list of examples.

**Footnotes that are sources (Owen, 2026-12-22: valuable, an important way
to look at form and back matter).** Footnotes are always back matter, but
they do two different jobs:
- **Source by title footnote:** a footnote whose mark is on the title and
  which names the work the whole article draws on or reviews. Example:
  Chambers 1844 "Beau Brummell.*", "* The Life of George Brummell, Esq.… By
  Captain Jesse… London: Saunders and Otley." (also Chambers 1837
  "MANAGEMENT AND MISMANAGEMENT.*"). This attributes the whole article, so by
  the test above it is **form**: a *reviewed or sourced by title footnote*
  form, beside the sign-off and the end source line.
- **Sources in body footnotes:** footnotes marked in the text, citing works
  for particular passages ("* See Farnham's Great Western Prairies.", "*
  Voyage Round the World."). These document the article's reading but don't
  attribute the whole of it, so they are a **feature** (footnoted, with
  sources), and could be counted separately from explanatory footnotes.

Telling them apart should be easy after the full run: the mark's place (on
the title, or in the text) is in the OCR, and the pipeline already attaches
each footnote by its mark. Whether a body footnote cites a source or explains
could use a small word test ("See …", a title in italics or quotes, "vol.",
a publisher or date).

## Open questions for Owen

- Form vs feature (section above): which parts make the form, and which are
  features? Is the split suggested there right?
- Should "piece of a series" be a form (series heading + title), or a feature
  that any form can have?
- How fine should the front-matter sub-types be (byline, epigraph, source,
  headnote, dedication, …)?
