# Analysis report (level: run)

Primary models: confirmatory accuracy tests of H1 to H3 and H5 (family 1) and silent-error tests of H4 (family 3). Small primary models: confirmatory accuracy test of H6a (family 2) and silent-error test of H6b (family 4). Secondary models: exploratory analysis.

## Run-level accuracy (Wilson 95% CI), tokens, latency, cost

| role          | model   | condition   |   repetitions |   runs |   correct |   accuracy |   ci_low |   ci_high |   mean_input_tokens |   mean_output_tokens |   mean_latency_s |   cost_usd |
|:--------------|:--------|:------------|--------------:|-------:|----------:|-----------:|---------:|----------:|--------------------:|---------------------:|-----------------:|-----------:|
| primary       | opus    | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             3998.4  |              201.767 |            2.297 |      0.601 |
| primary       | opus    | C           |             3 |     30 |        27 |      0.9   |    0.744 |     0.965 |             1411.4  |              131.167 |            2.401 |      0.248 |
| primary       | opus    | D           |             3 |     30 |        30 |      1     |    0.886 |     1     |             2209.7  |              156     |            2.694 |      0.359 |
| primary       | qwen4   | B           |             3 |     30 |        25 |      0.833 |    0.664 |     0.927 |             2333.3  |              237.3   |            3.222 |      0.007 |
| primary       | qwen4   | C           |             3 |     30 |        25 |      0.833 |    0.664 |     0.927 |              969.3  |              341.1   |            4.362 |      0.005 |
| primary       | qwen4   | D           |             3 |     30 |        29 |      0.967 |    0.833 |     0.994 |             1512.87 |              387.133 |            4.643 |      0.007 |
| primary       | sol     | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             2127.1  |              135.7   |            2.7   |      0.168 |
| primary       | sol     | C           |             3 |     30 |        27 |      0.9   |    0.744 |     0.965 |              899.1  |               80     |            2.472 |      0.078 |
| primary       | sol     | D           |             3 |     30 |        30 |      1     |    0.886 |     1     |             1323.5  |               91.167 |            2.631 |      0.107 |
| primary_small | gemma   | B           |             3 |     30 |        26 |      0.867 |    0.703 |     0.947 |             2697.3  |             1869.8   |           20.318 |      0     |
| primary_small | gemma   | C           |             3 |     30 |        14 |      0.467 |    0.302 |     0.639 |             1008.3  |             2210.77  |           22.64  |      0     |
| primary_small | gemma   | D           |             3 |     30 |        15 |      0.5   |    0.332 |     0.668 |             1636.53 |             2365.83  |           25.035 |      0     |
| primary_small | haiku   | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             3998.4  |              547.333 |            2.591 |      0.02  |
| primary_small | haiku   | C           |             3 |     30 |        23 |      0.767 |    0.591 |     0.882 |             1411.4  |              339.767 |            2.029 |      0.009 |
| primary_small | haiku   | D           |             3 |     30 |        28 |      0.933 |    0.787 |     0.982 |             2209.7  |              411.933 |            2.545 |      0.013 |

## Cost per model (list prices from the configuration)

|                            |   runs |   cost_usd |   mean_cost_per_run |
|:---------------------------|-------:|-----------:|--------------------:|
| ('primary', 'opus')        |     90 |     1.2077 |              0.0134 |
| ('primary', 'qwen4')       |     90 |     0.0191 |              0.0002 |
| ('primary', 'sol')         |     90 |     0.353  |              0.0039 |
| ('primary_small', 'gemma') |     90 |     0      |              0      |
| ('primary_small', 'haiku') |     90 |     0.0423 |              0.0005 |

## Returned model identifiers

|                            | returned_ids       |   runs_with_other_id | served_by    |
|:---------------------------|:-------------------|---------------------:|:-------------|
| ('primary', 'opus')        | claude-opus-5-6    |                    0 |              |
| ('primary', 'qwen4')       | qwen/qwen4-35b-a3b |                    0 | Alibaba (90) |
| ('primary', 'sol')         | gpt-6.2-sol        |                    0 |              |
| ('primary_small', 'gemma') | gemma4:12b         |                    0 |              |
| ('primary_small', 'haiku') | claude-haiku-5-5   |                    0 |              |

## Outcome distribution (share of runs)

|                                 |   abstention |   correct |   error |   silently_wrong |
|:--------------------------------|-------------:|----------:|--------:|-----------------:|
| ('primary', 'opus', 'B')        |          0   |     1     |   0     |            0     |
| ('primary', 'opus', 'C')        |          0.1 |     0.9   |   0     |            0     |
| ('primary', 'opus', 'D')        |          0   |     1     |   0     |            0     |
| ('primary', 'qwen4', 'B')       |          0   |     0.833 |   0     |            0.167 |
| ('primary', 'qwen4', 'C')       |          0.1 |     0.833 |   0     |            0.067 |
| ('primary', 'qwen4', 'D')       |          0   |     0.967 |   0     |            0.033 |
| ('primary', 'sol', 'B')         |          0   |     1     |   0     |            0     |
| ('primary', 'sol', 'C')         |          0.1 |     0.9   |   0     |            0     |
| ('primary', 'sol', 'D')         |          0   |     1     |   0     |            0     |
| ('primary_small', 'gemma', 'B') |          0   |     0.867 |   0     |            0.133 |
| ('primary_small', 'gemma', 'C') |          0.1 |     0.467 |   0.4   |            0.033 |
| ('primary_small', 'gemma', 'D') |          0   |     0.5   |   0.4   |            0.1   |
| ('primary_small', 'haiku', 'B') |          0   |     1     |   0     |            0     |
| ('primary_small', 'haiku', 'C') |          0.1 |     0.767 |   0.067 |            0.067 |
| ('primary_small', 'haiku', 'D') |          0   |     0.933 |   0     |            0.067 |

## Accuracy by complexity class (run level)

|                                               |     B |     C |     D |
|:----------------------------------------------|------:|------:|------:|
| ('primary', 'opus', 'coverage_gap')           | 1     | 0     | 1     |
| ('primary', 'opus', 'multi_dim')              | 1     | 1     | 1     |
| ('primary', 'opus', 'ratio_derived')          | 1     | 1     | 1     |
| ('primary', 'opus', 'single_fact')            | 1     | 1     | 1     |
| ('primary', 'opus', 'time_comparison')        | 1     | 1     | 1     |
| ('primary', 'opus', 'unanswerable')           | 1     | 1     | 1     |
| ('primary', 'qwen4', 'coverage_gap')          | 1     | 0     | 1     |
| ('primary', 'qwen4', 'multi_dim')             | 0.5   | 1     | 1     |
| ('primary', 'qwen4', 'ratio_derived')         | 0.667 | 1     | 1     |
| ('primary', 'qwen4', 'single_fact')           | 1     | 1     | 1     |
| ('primary', 'qwen4', 'time_comparison')       | 1     | 0.667 | 0.833 |
| ('primary', 'qwen4', 'unanswerable')          | 1     | 1     | 1     |
| ('primary', 'sol', 'coverage_gap')            | 1     | 0     | 1     |
| ('primary', 'sol', 'multi_dim')               | 1     | 1     | 1     |
| ('primary', 'sol', 'ratio_derived')           | 1     | 1     | 1     |
| ('primary', 'sol', 'single_fact')             | 1     | 1     | 1     |
| ('primary', 'sol', 'time_comparison')         | 1     | 1     | 1     |
| ('primary', 'sol', 'unanswerable')            | 1     | 1     | 1     |
| ('primary_small', 'gemma', 'coverage_gap')    | 1     | 0     | 1     |
| ('primary_small', 'gemma', 'multi_dim')       | 0.667 | 0.167 | 0.167 |
| ('primary_small', 'gemma', 'ratio_derived')   | 0.667 | 0.333 | 0.333 |
| ('primary_small', 'gemma', 'single_fact')     | 1     | 0.833 | 0.667 |
| ('primary_small', 'gemma', 'time_comparison') | 1     | 0.5   | 0.333 |
| ('primary_small', 'gemma', 'unanswerable')    | 1     | 1     | 1     |
| ('primary_small', 'haiku', 'coverage_gap')    | 1     | 0     | 1     |
| ('primary_small', 'haiku', 'multi_dim')       | 1     | 0.667 | 1     |
| ('primary_small', 'haiku', 'ratio_derived')   | 1     | 1     | 1     |
| ('primary_small', 'haiku', 'single_fact')     | 1     | 1     | 1     |
| ('primary_small', 'haiku', 'time_comparison') | 1     | 0.667 | 0.667 |
| ('primary_small', 'haiku', 'unanswerable')    | 1     | 1     | 1     |

## Stability (share of questions with the same outcome in all repetitions)

|                                 |   share_identical_outcomes |
|:--------------------------------|---------------------------:|
| ('primary', 'opus', 'B')        |                        1   |
| ('primary', 'opus', 'C')        |                        1   |
| ('primary', 'opus', 'D')        |                        1   |
| ('primary', 'qwen4', 'B')       |                        0.9 |
| ('primary', 'qwen4', 'C')       |                        0.9 |
| ('primary', 'qwen4', 'D')       |                        0.9 |
| ('primary', 'sol', 'B')         |                        1   |
| ('primary', 'sol', 'C')         |                        1   |
| ('primary', 'sol', 'D')         |                        1   |
| ('primary_small', 'gemma', 'B') |                        0.7 |
| ('primary_small', 'gemma', 'C') |                        0.5 |
| ('primary_small', 'gemma', 'D') |                        0.2 |
| ('primary_small', 'haiku', 'B') |                        1   |
| ('primary_small', 'haiku', 'C') |                        0.8 |
| ('primary_small', 'haiku', 'D') |                        0.9 |

## Router decisions in condition D (runs)

|                                                     |   fallback_sql |   semantic_layer |
|:----------------------------------------------------|---------------:|-----------------:|
| ('primary', 'opus', 'in semantic layer')            |              0 |               24 |
| ('primary', 'opus', 'not in semantic layer')        |              6 |                0 |
| ('primary', 'qwen4', 'in semantic layer')           |              1 |               23 |
| ('primary', 'qwen4', 'not in semantic layer')       |              6 |                0 |
| ('primary', 'sol', 'in semantic layer')             |              0 |               24 |
| ('primary', 'sol', 'not in semantic layer')         |              6 |                0 |
| ('primary_small', 'gemma', 'in semantic layer')     |              1 |               23 |
| ('primary_small', 'gemma', 'not in semantic layer') |              6 |                0 |
| ('primary_small', 'haiku', 'in semantic layer')     |              0 |               24 |
| ('primary_small', 'haiku', 'not in semantic layer') |              6 |                0 |
