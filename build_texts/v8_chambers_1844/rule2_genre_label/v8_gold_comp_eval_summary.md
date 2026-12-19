# v8 scored against the gold article list

Written by `evaluation/evaluating_v2_article_extraction/score_gold.py`; definitions in its docstring. Gold list:
`build_texts/v8_chambers_1844/gold_article_list_build_v8.csv` (annotated from the printed pages only).

## Items and boundaries

|                         | chambers_1844   | all        |
|:------------------------|:----------------|:-----------|
| gold items              | 9               | 9          |
| pipeline articles       | 10              | 10         |
| exact                   | 8/9 (89%)       | 8/9 (89%)  |
| merged                  | 0/9 (0%)        | 0/9 (0%)   |
| split                   | 1/9 (11%)       | 1/9 (11%)  |
| lost                    | 0/9 (0%)        | 0/9 (0%)   |
| boundary recall         | 9/9 (100%)      | 9/9 (100%) |
| boundary precision      | 9/10 (90%)      | 9/10 (90%) |
| extra pipeline articles | 1               | 1          |

## Fields (items that open their own article)

|                                       | chambers_1844   | all          |
|:--------------------------------------|:----------------|:-------------|
| items scored (open their own article) | 9               | 9            |
| title                                 | 9/9 (100%)      | 9/9 (100%)   |
| front matter pieces in place          | 2/4 (50%)       | 2/4 (50%)    |
| back matter pieces in place           | 10/10 (100%)    | 10/10 (100%) |
| series (where either has one)         | 1/1 (100%)      | 1/1 (100%)   |
| continued from                        | 9/9 (100%)      | 9/9 (100%)   |
| to be continued                       | 9/9 (100%)      | 9/9 (100%)   |
| editorial notice / article            | 9/9 (100%)      | 9/9 (100%)   |
| illustration count                    | 9/9 (100%)      | 9/9 (100%)   |
| issue number                          | 9/9 (100%)      | 9/9 (100%)   |
| issue date                            | 9/9 (100%)      | 9/9 (100%)   |

## Front / back matter pieces

| kind                   |   in place |   in text |   total |
|:-----------------------|-----------:|----------:|--------:|
| back matter            |          2 |         0 |       2 |
| back matter (footnote) |          8 |         0 |       8 |
| front matter           |          2 |         2 |       4 |
| total                  |         12 |         2 |      14 |

## Imprints

| volume        |   complete |   total |
|:--------------|-----------:|--------:|
| chambers_1844 |          1 |       1 |
| total         |          1 |       1 |
