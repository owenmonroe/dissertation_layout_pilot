# v7 scored against the gold article list

Written by `evaluation/evaluating_v2_article_extraction/score_gold.py`; definitions in its docstring. Gold list:
`evaluation/evaluating_v7_article_extraction/gold_article_list_test_v7.csv` (annotated from the printed pages only).

## Items and boundaries

|                         | chambers_1836   | penny_1835   | saturday_1838   | all         |
|:------------------------|:----------------|:-------------|:----------------|:------------|
| gold items              | 38              | 12           | 17              | 67          |
| pipeline articles       | 52              | 20           | 18              | 90          |
| exact                   | 33/38 (87%)     | 10/12 (83%)  | 13/17 (76%)     | 56/67 (84%) |
| merged                  | 0/38 (0%)       | 0/12 (0%)    | 2/17 (12%)      | 2/67 (3%)   |
| split                   | 5/38 (13%)      | 2/12 (17%)   | 2/17 (12%)      | 9/67 (13%)  |
| lost                    | 0/38 (0%)       | 0/12 (0%)    | 0/17 (0%)       | 0/67 (0%)   |
| boundary recall         | 38/38 (100%)    | 12/12 (100%) | 16/17 (94%)     | 66/67 (99%) |
| boundary precision      | 38/52 (73%)     | 12/20 (60%)  | 16/18 (89%)     | 66/90 (73%) |
| extra pipeline articles | 14              | 8            | 2               | 24          |

## Fields (items that open their own article)

|                                       | chambers_1836   | penny_1835   | saturday_1838   | all          |
|:--------------------------------------|:----------------|:-------------|:----------------|:-------------|
| items scored (open their own article) | 38              | 12           | 16              | 66           |
| title                                 | 36/38 (95%)     | 12/12 (100%) | 14/16 (88%)     | 62/66 (94%)  |
| front matter pieces in place          | 3/5 (60%)       | 1/1 (100%)   | 0/1 (0%)        | 4/7 (57%)    |
| back matter pieces in place           | 16/16 (100%)    | 5/5 (100%)   | 10/13 (77%)     | 31/34 (91%)  |
| series (where either has one)         | 3/5 (60%)       | –            | 1/5 (20%)       | 4/10 (40%)   |
| continued from                        | 38/38 (100%)    | 12/12 (100%) | 16/16 (100%)    | 66/66 (100%) |
| to be continued                       | 38/38 (100%)    | 12/12 (100%) | 16/16 (100%)    | 66/66 (100%) |
| editorial notice / article            | 38/38 (100%)    | 12/12 (100%) | 16/16 (100%)    | 66/66 (100%) |
| illustration count                    | 38/38 (100%)    | 11/12 (92%)  | 16/16 (100%)    | 65/66 (98%)  |
| issue number                          | 38/38 (100%)    | 5/12 (42%)   | 16/16 (100%)    | 59/66 (89%)  |
| issue date                            | 38/38 (100%)    | 12/12 (100%) | 16/16 (100%)    | 66/66 (100%) |

## Front / back matter pieces

| kind                   |   in place |   in text |   in title |   missing |   total |
|:-----------------------|-----------:|----------:|-----------:|----------:|--------:|
| back matter            |         18 |         1 |          0 |         1 |      20 |
| back matter (footnote) |         13 |         1 |          0 |         0 |      14 |
| front matter           |          4 |         1 |          1 |         1 |       7 |
| total                  |         35 |         3 |          1 |         2 |      41 |

## Imprints

| volume        |   complete |   missing |   total |
|:--------------|-----------:|----------:|--------:|
| chambers_1836 |          3 |         0 |       3 |
| penny_1835    |          3 |         0 |       3 |
| saturday_1838 |          2 |         1 |       3 |
| total         |          8 |         1 |       9 |
