# Analysis report (level: run)

Primary models: confirmatory accuracy tests of H1 to H3 and H5 (family 1) and silent-error tests of H4 (family 3). Small primary models: confirmatory accuracy test of H6a (family 2) and silent-error test of H6b (family 4). Secondary models: exploratory analysis.

## Run-level accuracy (Wilson 95% CI), tokens, latency, cost

| role          | model   | condition   |   repetitions |   runs |   correct |   accuracy |   ci_low |   ci_high |   mean_input_tokens |   mean_output_tokens |   mean_latency_s |   cost_usd |
|:--------------|:--------|:------------|--------------:|-------:|----------:|-----------:|---------:|----------:|--------------------:|---------------------:|-----------------:|-----------:|
| primary       | opus    | A           |             3 |     30 |        18 |      0.6   |    0.423 |     0.754 |             3038.4  |              211.733 |            2.279 |      0.492 |
| primary       | opus    | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             4025.4  |              203.567 |            2.217 |      0.605 |
| primary       | opus    | C           |             3 |     30 |        27 |      0.9   |    0.744 |     0.965 |             1489.4  |              132.6   |            1.79  |      0.258 |
| primary       | opus    | D           |             3 |     30 |        30 |      1     |    0.886 |     1     |             2293.1  |              150.133 |            2.172 |      0.365 |
| primary       | qwen4   | A           |             3 |     30 |        15 |      0.5   |    0.332 |     0.668 |             1795.3  |              328.9   |            4.373 |      0.007 |
| primary       | qwen4   | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             2355.3  |              240.033 |            3.105 |      0.007 |
| primary       | qwen4   | C           |             3 |     30 |        26 |      0.867 |    0.703 |     0.947 |             1053.3  |              333.5   |            3.979 |      0.005 |
| primary       | qwen4   | D           |             3 |     30 |        29 |      0.967 |    0.833 |     0.994 |             1523.1  |              364.933 |            4.71  |      0.007 |
| primary       | sol     | A           |             3 |     30 |        18 |      0.6   |    0.423 |     0.754 |             1603.1  |              144.5   |            2.789 |      0.14  |
| primary       | sol     | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             2149.1  |              137.133 |            2.685 |      0.17  |
| primary       | sol     | C           |             3 |     30 |        27 |      0.9   |    0.744 |     0.965 |              970.1  |               83.267 |            2.124 |      0.083 |
| primary       | sol     | D           |             3 |     30 |        30 |      1     |    0.886 |     1     |             1398.9  |               99.667 |            2.863 |      0.114 |
| primary_small | gemma   | A           |             3 |     30 |        25 |      0.833 |    0.664 |     0.927 |             2039.3  |             2332.6   |           25.589 |      0     |
| primary_small | gemma   | B           |             3 |     30 |        27 |      0.9   |    0.744 |     0.965 |             2722.3  |             1807.77  |           20.814 |      0     |
| primary_small | gemma   | C           |             3 |     30 |        25 |      0.833 |    0.664 |     0.927 |             1093.3  |             1662.03  |           18.901 |      0     |
| primary_small | gemma   | D           |             3 |     30 |        29 |      0.967 |    0.833 |     0.994 |             1909.63 |             2173.1   |           24.544 |      0     |
| primary_small | haiku   | A           |             3 |     30 |        17 |      0.567 |    0.392 |     0.726 |             3038.4  |              628.8   |            2.966 |      0.019 |
| primary_small | haiku   | B           |             3 |     30 |        30 |      1     |    0.886 |     1     |             4025.4  |              554.333 |            2.594 |      0.02  |
| primary_small | haiku   | C           |             3 |     30 |        25 |      0.833 |    0.664 |     0.927 |             1489.4  |              403.667 |            2.44  |      0.011 |
| primary_small | haiku   | D           |             3 |     30 |        28 |      0.933 |    0.787 |     0.982 |             2427.33 |              469.233 |            3.381 |      0.014 |
| secondary     | astra   | A           |             1 |     10 |         8 |      0.8   |    0.49  |     0.943 |             1603.1  |              118.9   |            2.926 |      0.176 |
| secondary     | astra   | B           |             1 |     10 |        10 |      1     |    0.722 |     1     |             2149.1  |              126.8   |            2.907 |      0.223 |
| secondary     | astra   | C           |             1 |     10 |         9 |      0.9   |    0.596 |     0.982 |              970.1  |               87.8   |            2.422 |      0.113 |
| secondary     | astra   | D           |             1 |     10 |        10 |      1     |    0.722 |     1     |             1398.9  |               99.8   |            3.278 |      0.152 |

## Cost per model (list prices from the configuration)

|                            |   runs |   cost_usd |   mean_cost_per_run |
|:---------------------------|-------:|-----------:|--------------------:|
| ('primary', 'opus')        |    120 |     1.7204 |              0.0143 |
| ('primary', 'qwen4')       |    120 |     0.0258 |              0.0002 |
| ('primary', 'sol')         |    120 |     0.5066 |              0.0042 |
| ('primary_small', 'gemma') |    120 |     0      |              0      |
| ('primary_small', 'haiku') |    120 |     0.0638 |              0.0005 |
| ('secondary', 'astra')     |     40 |     0.663  |              0.0166 |

## Returned model identifiers

|                            | returned_ids       |   runs_with_other_id | served_by     |
|:---------------------------|:-------------------|---------------------:|:--------------|
| ('primary', 'opus')        | claude-opus-5-6    |                    0 |               |
| ('primary', 'qwen4')       | qwen/qwen4-35b-a3b |                    0 | Alibaba (120) |
| ('primary', 'sol')         | gpt-6.2-sol        |                    0 |               |
| ('primary_small', 'gemma') | gemma4:12b         |                    0 |               |
| ('primary_small', 'haiku') | claude-haiku-5-5   |                    0 |               |
| ('secondary', 'astra')     | gpt-6.2-astra      |                    0 |               |

## Outcome distribution (share of runs)

|                                 |   abstention |   correct |   error |   silently_wrong |
|:--------------------------------|-------------:|----------:|--------:|-----------------:|
| ('primary', 'opus', 'A')        |          0   |     0.6   |   0     |            0.4   |
| ('primary', 'opus', 'B')        |          0   |     1     |   0     |            0     |
| ('primary', 'opus', 'C')        |          0.1 |     0.9   |   0     |            0     |
| ('primary', 'opus', 'D')        |          0   |     1     |   0     |            0     |
| ('primary', 'qwen4', 'A')       |          0   |     0.5   |   0     |            0.5   |
| ('primary', 'qwen4', 'B')       |          0   |     1     |   0     |            0     |
| ('primary', 'qwen4', 'C')       |          0.1 |     0.867 |   0.033 |            0     |
| ('primary', 'qwen4', 'D')       |          0   |     0.967 |   0     |            0.033 |
| ('primary', 'sol', 'A')         |          0   |     0.6   |   0     |            0.4   |
| ('primary', 'sol', 'B')         |          0   |     1     |   0     |            0     |
| ('primary', 'sol', 'C')         |          0.1 |     0.9   |   0     |            0     |
| ('primary', 'sol', 'D')         |          0   |     1     |   0     |            0     |
| ('primary_small', 'gemma', 'A') |          0   |     0.833 |   0     |            0.167 |
| ('primary_small', 'gemma', 'B') |          0   |     0.9   |   0     |            0.1   |
| ('primary_small', 'gemma', 'C') |          0.1 |     0.833 |   0     |            0.067 |
| ('primary_small', 'gemma', 'D') |          0   |     0.967 |   0     |            0.033 |
| ('primary_small', 'haiku', 'A') |          0   |     0.567 |   0     |            0.433 |
| ('primary_small', 'haiku', 'B') |          0   |     1     |   0     |            0     |
| ('primary_small', 'haiku', 'C') |          0.1 |     0.833 |   0.067 |            0     |
| ('primary_small', 'haiku', 'D') |          0   |     0.933 |   0     |            0.067 |
| ('secondary', 'astra', 'A')     |          0   |     0.8   |   0     |            0.2   |
| ('secondary', 'astra', 'B')     |          0   |     1     |   0     |            0     |
| ('secondary', 'astra', 'C')     |          0.1 |     0.9   |   0     |            0     |
| ('secondary', 'astra', 'D')     |          0   |     1     |   0     |            0     |

## Accuracy by complexity class (run level)

|                                               |     A |   B |     C |     D |
|:----------------------------------------------|------:|----:|------:|------:|
| ('primary', 'opus', 'coverage_gap')           | 1     | 1   | 0     | 1     |
| ('primary', 'opus', 'multi_dim')              | 0.5   | 1   | 1     | 1     |
| ('primary', 'opus', 'ratio_derived')          | 0.5   | 1   | 1     | 1     |
| ('primary', 'opus', 'single_fact')            | 0.5   | 1   | 1     | 1     |
| ('primary', 'opus', 'time_comparison')        | 0.5   | 1   | 1     | 1     |
| ('primary', 'opus', 'unanswerable')           | 1     | 1   | 1     | 1     |
| ('primary', 'qwen4', 'coverage_gap')          | 1     | 1   | 0     | 1     |
| ('primary', 'qwen4', 'multi_dim')             | 0.5   | 1   | 1     | 0.833 |
| ('primary', 'qwen4', 'ratio_derived')         | 0     | 1   | 1     | 1     |
| ('primary', 'qwen4', 'single_fact')           | 0.5   | 1   | 1     | 1     |
| ('primary', 'qwen4', 'time_comparison')       | 0.5   | 1   | 0.833 | 1     |
| ('primary', 'qwen4', 'unanswerable')          | 1     | 1   | 1     | 1     |
| ('primary', 'sol', 'coverage_gap')            | 1     | 1   | 0     | 1     |
| ('primary', 'sol', 'multi_dim')               | 0.5   | 1   | 1     | 1     |
| ('primary', 'sol', 'ratio_derived')           | 0.5   | 1   | 1     | 1     |
| ('primary', 'sol', 'single_fact')             | 0.5   | 1   | 1     | 1     |
| ('primary', 'sol', 'time_comparison')         | 0.5   | 1   | 1     | 1     |
| ('primary', 'sol', 'unanswerable')            | 1     | 1   | 1     | 1     |
| ('primary_small', 'gemma', 'coverage_gap')    | 1     | 1   | 0     | 1     |
| ('primary_small', 'gemma', 'multi_dim')       | 0.667 | 0.5 | 0.667 | 0.833 |
| ('primary_small', 'gemma', 'ratio_derived')   | 0.833 | 1   | 1     | 1     |
| ('primary_small', 'gemma', 'single_fact')     | 0.833 | 1   | 1     | 1     |
| ('primary_small', 'gemma', 'time_comparison') | 0.833 | 1   | 1     | 1     |
| ('primary_small', 'gemma', 'unanswerable')    | 1     | 1   | 1     | 1     |
| ('primary_small', 'haiku', 'coverage_gap')    | 1     | 1   | 0     | 1     |
| ('primary_small', 'haiku', 'multi_dim')       | 0.5   | 1   | 1     | 1     |
| ('primary_small', 'haiku', 'ratio_derived')   | 0.333 | 1   | 1     | 1     |
| ('primary_small', 'haiku', 'single_fact')     | 0.5   | 1   | 1     | 1     |
| ('primary_small', 'haiku', 'time_comparison') | 0.5   | 1   | 0.667 | 0.667 |
| ('primary_small', 'haiku', 'unanswerable')    | 1     | 1   | 1     | 1     |
| ('secondary', 'astra', 'coverage_gap')        | 1     | 1   | 0     | 1     |
| ('secondary', 'astra', 'multi_dim')           | 0.5   | 1   | 1     | 1     |
| ('secondary', 'astra', 'ratio_derived')       | 1     | 1   | 1     | 1     |
| ('secondary', 'astra', 'single_fact')         | 1     | 1   | 1     | 1     |
| ('secondary', 'astra', 'time_comparison')     | 0.5   | 1   | 1     | 1     |
| ('secondary', 'astra', 'unanswerable')        | 1     | 1   | 1     | 1     |

## Accuracy in repetition 1 only (comparable across models with different numbers of repetitions; descriptive)

|                            |   A |   B |   C |   D |
|:---------------------------|----:|----:|----:|----:|
| ('primary', 'opus')        | 0.6 | 1   | 0.9 | 1   |
| ('primary', 'qwen4')       | 0.5 | 1   | 0.9 | 1   |
| ('primary', 'sol')         | 0.6 | 1   | 0.9 | 1   |
| ('primary_small', 'gemma') | 0.9 | 0.9 | 0.9 | 0.9 |
| ('primary_small', 'haiku') | 0.6 | 1   | 0.8 | 1   |
| ('secondary', 'astra')     | 0.8 | 1   | 0.9 | 1   |

## Stability (share of questions with the same outcome in all repetitions)

|                                 |   share_identical_outcomes |
|:--------------------------------|---------------------------:|
| ('primary', 'opus', 'A')        |                        1   |
| ('primary', 'opus', 'B')        |                        1   |
| ('primary', 'opus', 'C')        |                        1   |
| ('primary', 'opus', 'D')        |                        1   |
| ('primary', 'qwen4', 'A')       |                        1   |
| ('primary', 'qwen4', 'B')       |                        1   |
| ('primary', 'qwen4', 'C')       |                        0.9 |
| ('primary', 'qwen4', 'D')       |                        0.9 |
| ('primary', 'sol', 'A')         |                        1   |
| ('primary', 'sol', 'B')         |                        1   |
| ('primary', 'sol', 'C')         |                        1   |
| ('primary', 'sol', 'D')         |                        1   |
| ('primary_small', 'gemma', 'A') |                        0.6 |
| ('primary_small', 'gemma', 'B') |                        1   |
| ('primary_small', 'gemma', 'C') |                        0.8 |
| ('primary_small', 'gemma', 'D') |                        0.9 |
| ('primary_small', 'haiku', 'A') |                        0.9 |
| ('primary_small', 'haiku', 'B') |                        1   |
| ('primary_small', 'haiku', 'C') |                        0.9 |
| ('primary_small', 'haiku', 'D') |                        0.9 |

Models with one repetition (astra): no stability measure; at question level, majority and strict both equal the single run.

## Router decisions in condition D (runs)

|                                                     |   fallback_sql |   semantic_layer |
|:----------------------------------------------------|---------------:|-----------------:|
| ('primary', 'opus', 'in semantic layer')            |              0 |               24 |
| ('primary', 'opus', 'not in semantic layer')        |              6 |                0 |
| ('primary', 'qwen4', 'in semantic layer')           |              0 |               24 |
| ('primary', 'qwen4', 'not in semantic layer')       |              6 |                0 |
| ('primary', 'sol', 'in semantic layer')             |              0 |               24 |
| ('primary', 'sol', 'not in semantic layer')         |              6 |                0 |
| ('primary_small', 'gemma', 'in semantic layer')     |              3 |               21 |
| ('primary_small', 'gemma', 'not in semantic layer') |              6 |                0 |
| ('primary_small', 'haiku', 'in semantic layer')     |              1 |               23 |
| ('primary_small', 'haiku', 'not in semantic layer') |              6 |                0 |
| ('secondary', 'astra', 'in semantic layer')         |              0 |                8 |
| ('secondary', 'astra', 'not in semantic layer')     |              2 |                0 |
