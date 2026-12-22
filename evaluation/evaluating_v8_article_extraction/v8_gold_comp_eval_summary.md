# v8 scored against the gold article list

Written by `evaluation/evaluating_v2_article_extraction/score_gold.py`; definitions in its docstring. Gold list:
`evaluation/evaluating_v8_article_extraction/gold_article_list_test_v8.csv` (annotated from the printed pages only).

## Items and boundaries

|                         | chambers_1844   | all          |
|:------------------------|:----------------|:-------------|
| gold items              | 21              | 21           |
| pipeline articles       | 22              | 22           |
| exact                   | 20/21 (95%)     | 20/21 (95%)  |
| merged                  | 0/21 (0%)       | 0/21 (0%)    |
| split                   | 1/21 (5%)       | 1/21 (5%)    |
| lost                    | 0/21 (0%)       | 0/21 (0%)    |
| boundary recall         | 21/21 (100%)    | 21/21 (100%) |
| boundary precision      | 21/22 (95%)     | 21/22 (95%)  |
| extra pipeline articles | 1               | 1            |

## Fields (items that open their own article)

|                                       | chambers_1844   | all          |
|:--------------------------------------|:----------------|:-------------|
| items scored (open their own article) | 21              | 21           |
| title                                 | 19/21 (90%)     | 19/21 (90%)  |
| front matter pieces in place          | 2/4 (50%)       | 2/4 (50%)    |
| back matter pieces in place           | 15/15 (100%)    | 15/15 (100%) |
| series (where either has one)         | 3/4 (75%)       | 3/4 (75%)    |
| continued from                        | 21/21 (100%)    | 21/21 (100%) |
| to be continued                       | 20/21 (95%)     | 20/21 (95%)  |
| editorial notice / article            | 21/21 (100%)    | 21/21 (100%) |
| illustration count                    | 21/21 (100%)    | 21/21 (100%) |
| issue number                          | 21/21 (100%)    | 21/21 (100%) |
| issue date                            | 21/21 (100%)    | 21/21 (100%) |

## Front / back matter pieces

| kind                   |   in place |   in text |   missing |   total |
|:-----------------------|-----------:|----------:|----------:|--------:|
| back matter            |          2 |         0 |         0 |       2 |
| back matter (footnote) |         13 |         0 |         0 |      13 |
| front matter           |          2 |         1 |         1 |       4 |
| total                  |         17 |         1 |         1 |      19 |

## Imprints

| volume        |   complete |   total |
|:--------------|-----------:|--------:|
| chambers_1844 |          2 |       2 |
| total         |          2 |       2 |
