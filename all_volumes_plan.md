# Plan: applying the pipeline to all magazine volumes

A working plan for running the article-extraction pipeline over every volume
of the Penny Magazine, the Saturday Magazine and Chambers's Journal. Notes
and suggestions are added here as they come up; none is decided until it
says so.

## Before the full run

1. Write `v7_decisions.md` and freeze v7 (tag, outputs kept beside v1–v6).
2. Final held-out test: new test text, gold list written before the run,
   scored once. This is the score reported for the pipeline.
3. OCR text evaluation (word and character error rates).

## Notes and suggestions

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

- Frozen v1–v6 outputs keep their current keys.
- One mapping table (old key → new key) is kept for the earlier outputs and
  gold lists, so no scorer needs its own aliases.
- Gold lists use the same keys as the pipeline.

**Open question.** What counts as an edition, and how to tell one from
another within a volume: the full Chambers Vol. 9 is not all US-printed
(Owen, 2026-12-02). Revisit with Owen's reading of the full volume.
