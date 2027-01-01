# Analysis report (level: run)

Primary models: confirmatory accuracy tests of H1 to H3 and H5 (family 1) and silent-error tests of H4 (family 3). Small primary models: confirmatory accuracy test of H6a (family 2) and silent-error test of H6b (family 4). Secondary models: exploratory analysis.

## Run-level accuracy (Wilson 95% CI), tokens, latency, cost

| role          | model   | condition   |   repetitions |   runs |   correct |   accuracy |   ci_low |   ci_high |   mean_input_tokens |   mean_output_tokens |   mean_latency_s |   cost_usd |
|:--------------|:--------|:------------|--------------:|-------:|----------:|-----------:|---------:|----------:|--------------------:|---------------------:|-----------------:|-----------:|
| primary       | opus    | A           |             3 |    270 |       151 |      0.559 |    0.5   |     0.617 |            3035.26  |              223.793 |            2.309 |      4.487 |
| primary       | opus    | B           |             3 |    270 |       270 |      1     |    0.986 |     1     |            4022.26  |              202.17  |            2.828 |      5.436 |
| primary       | opus    | C           |             3 |    270 |       253 |      0.937 |    0.901 |     0.96  |            1486.26  |              135.285 |            1.704 |      2.336 |
| primary       | opus    | D           |             3 |    270 |       270 |      1     |    0.986 |     1     |            1932.57  |              149.578 |            1.948 |      2.895 |
| primary       | qwen4   | A           |             3 |    270 |       117 |      0.433 |    0.376 |     0.493 |            1793.04  |              329.063 |            4.04  |      0.061 |
| primary       | qwen4   | B           |             3 |    270 |       265 |      0.981 |    0.957 |     0.992 |            2353.04  |              252.43  |            3.193 |      0.063 |
| primary       | qwen4   | C           |             3 |    270 |       234 |      0.867 |    0.821 |     0.902 |            1051.04  |              342.115 |            4.045 |      0.05  |
| primary       | qwen4   | D           |             3 |    270 |       261 |      0.967 |    0.938 |     0.982 |            1364.47  |              363.748 |            4.373 |      0.057 |
| primary       | sol     | A           |             3 |    270 |       153 |      0.567 |    0.507 |     0.624 |            1600.71  |              137.563 |            2.772 |      1.236 |
| primary       | sol     | B           |             3 |    270 |       267 |      0.989 |    0.968 |     0.996 |            2146.71  |              124.233 |            2.609 |      1.495 |
| primary       | sol     | C           |             3 |    270 |       254 |      0.941 |    0.906 |     0.963 |             967.711 |               92.441 |            2.241 |      0.772 |
| primary       | sol     | D           |             3 |    270 |       270 |      1     |    0.986 |     1     |            1205.79  |              100.033 |            2.49  |      0.921 |
| primary_small | gemma   | A           |             3 |    270 |       187 |      0.693 |    0.635 |     0.745 |            2037.1   |             2511.71  |           23.869 |      0     |
| primary_small | gemma   | B           |             3 |    270 |       230 |      0.852 |    0.805 |     0.889 |            2720.1   |             1952.38  |           18.855 |      0     |
| primary_small | gemma   | C           |             3 |    270 |       224 |      0.83  |    0.78  |     0.87  |            1091.1   |             1792.32  |           17.431 |      0     |
| primary_small | gemma   | D           |             3 |    270 |       248 |      0.919 |    0.88  |     0.946 |            1513.9   |             2202.58  |           21.227 |      0     |
| primary_small | haiku   | A           |             3 |    270 |       135 |      0.5   |    0.441 |     0.559 |            3035.26  |              607.741 |            2.902 |      0.164 |
| primary_small | haiku   | B           |             3 |    270 |       260 |      0.963 |    0.933 |     0.98  |            4022.26  |              530.981 |            2.514 |      0.18  |
| primary_small | haiku   | C           |             3 |    270 |       233 |      0.863 |    0.817 |     0.899 |            1486.26  |              386.293 |            2.352 |      0.092 |
| primary_small | haiku   | D           |             3 |    270 |       250 |      0.926 |    0.888 |     0.952 |            2051.82  |              453.352 |            2.696 |      0.117 |
| secondary     | astra   | A           |             1 |     90 |        64 |      0.711 |    0.61  |     0.795 |            1600.71  |              120.178 |            2.884 |      1.585 |
| secondary     | astra   | B           |             1 |     90 |        89 |      0.989 |    0.94  |     0.998 |            2146.71  |              113.933 |            2.821 |      1.956 |
| secondary     | astra   | C           |             1 |     90 |        85 |      0.944 |    0.876 |     0.976 |             967.711 |               94.589 |            2.556 |      1.037 |
| secondary     | astra   | D           |             1 |     90 |        90 |      1     |    0.959 |     1     |            1205.79  |               99.933 |            2.806 |      1.228 |

## Cost per model (list prices from the configuration)

|                            |   runs |   cost_usd |   mean_cost_per_run |
|:---------------------------|-------:|-----------:|--------------------:|
| ('primary', 'opus')        |   1080 |    15.1529 |              0.014  |
| ('primary', 'qwen4')       |   1080 |     0.2314 |              0.0002 |
| ('primary', 'sol')         |   1080 |     4.4238 |              0.0041 |
| ('primary_small', 'gemma') |   1080 |     0      |              0      |
| ('primary_small', 'haiku') |   1080 |     0.5532 |              0.0005 |
| ('secondary', 'astra')     |    360 |     5.8061 |              0.0161 |

## Returned model identifiers

|                            | returned_ids       |   runs_with_other_id | served_by      |
|:---------------------------|:-------------------|---------------------:|:---------------|
| ('primary', 'opus')        | claude-opus-5-6    |                    0 |                |
| ('primary', 'qwen4')       | qwen/qwen4-35b-a3b |                    0 | Alibaba (1080) |
| ('primary', 'sol')         | gpt-6.2-sol        |                    0 |                |
| ('primary_small', 'gemma') | gemma4:12b         |                    0 |                |
| ('primary_small', 'haiku') | claude-haiku-5-5   |                    0 |                |
| ('secondary', 'astra')     | gpt-6.2-astra      |                    0 |                |

## Outcome distribution (share of runs)

|                                 |   abstention |   correct |   error |   silently_wrong |
|:--------------------------------|-------------:|----------:|--------:|-----------------:|
| ('primary', 'opus', 'A')        |        0     |     0.559 |   0     |            0.441 |
| ('primary', 'opus', 'B')        |        0     |     1     |   0     |            0     |
| ('primary', 'opus', 'C')        |        0.056 |     0.937 |   0.007 |            0     |
| ('primary', 'opus', 'D')        |        0     |     1     |   0     |            0     |
| ('primary', 'qwen4', 'A')       |        0     |     0.433 |   0     |            0.567 |
| ('primary', 'qwen4', 'B')       |        0     |     0.981 |   0     |            0.019 |
| ('primary', 'qwen4', 'C')       |        0.056 |     0.867 |   0.033 |            0.044 |
| ('primary', 'qwen4', 'D')       |        0     |     0.967 |   0.007 |            0.026 |
| ('primary', 'sol', 'A')         |        0     |     0.567 |   0     |            0.433 |
| ('primary', 'sol', 'B')         |        0     |     0.989 |   0     |            0.011 |
| ('primary', 'sol', 'C')         |        0.056 |     0.941 |   0.004 |            0     |
| ('primary', 'sol', 'D')         |        0     |     1     |   0     |            0     |
| ('primary_small', 'gemma', 'A') |        0     |     0.693 |   0.004 |            0.304 |
| ('primary_small', 'gemma', 'B') |        0     |     0.852 |   0.004 |            0.144 |
| ('primary_small', 'gemma', 'C') |        0.056 |     0.83  |   0.052 |            0.063 |
| ('primary_small', 'gemma', 'D') |        0     |     0.919 |   0.007 |            0.074 |
| ('primary_small', 'haiku', 'A') |        0     |     0.5   |   0     |            0.5   |
| ('primary_small', 'haiku', 'B') |        0     |     0.963 |   0     |            0.037 |
| ('primary_small', 'haiku', 'C') |        0.056 |     0.863 |   0.026 |            0.056 |
| ('primary_small', 'haiku', 'D') |        0     |     0.926 |   0     |            0.074 |
| ('secondary', 'astra', 'A')     |        0     |     0.711 |   0     |            0.289 |
| ('secondary', 'astra', 'B')     |        0     |     0.989 |   0     |            0.011 |
| ('secondary', 'astra', 'C')     |        0.056 |     0.944 |   0     |            0     |
| ('secondary', 'astra', 'D')     |        0     |     1     |   0     |            0     |

## Accuracy by complexity class (run level)

|                                               |     A |     B |     C |     D |
|:----------------------------------------------|------:|------:|------:|------:|
| ('primary', 'opus', 'coverage_gap')           | 0.4   | 1     | 0     | 1     |
| ('primary', 'opus', 'multi_dim')              | 0.75  | 1     | 1     | 1     |
| ('primary', 'opus', 'ratio_derived')          | 0.567 | 1     | 1     | 1     |
| ('primary', 'opus', 'single_fact')            | 0.65  | 1     | 1     | 1     |
| ('primary', 'opus', 'time_comparison')        | 0.2   | 1     | 0.967 | 1     |
| ('primary', 'opus', 'unanswerable')           | 1     | 1     | 1     | 1     |
| ('primary', 'qwen4', 'coverage_gap')          | 0.4   | 0.867 | 0     | 0.867 |
| ('primary', 'qwen4', 'multi_dim')             | 0.633 | 0.983 | 0.983 | 0.95  |
| ('primary', 'qwen4', 'ratio_derived')         | 0.183 | 0.983 | 0.95  | 1     |
| ('primary', 'qwen4', 'single_fact')           | 0.583 | 0.983 | 0.983 | 1     |
| ('primary', 'qwen4', 'time_comparison')       | 0.2   | 1     | 0.783 | 0.967 |
| ('primary', 'qwen4', 'unanswerable')          | 1     | 1     | 0.8   | 0.867 |
| ('primary', 'sol', 'coverage_gap')            | 0.4   | 1     | 0     | 1     |
| ('primary', 'sol', 'multi_dim')               | 0.75  | 1     | 1     | 1     |
| ('primary', 'sol', 'ratio_derived')           | 0.55  | 1     | 1     | 1     |
| ('primary', 'sol', 'single_fact')             | 0.7   | 1     | 1     | 1     |
| ('primary', 'sol', 'time_comparison')         | 0.2   | 0.95  | 0.983 | 1     |
| ('primary', 'sol', 'unanswerable')            | 1     | 1     | 1     | 1     |
| ('primary_small', 'gemma', 'coverage_gap')    | 0.667 | 1     | 0     | 0.933 |
| ('primary_small', 'gemma', 'multi_dim')       | 0.7   | 0.817 | 0.883 | 0.9   |
| ('primary_small', 'gemma', 'ratio_derived')   | 0.583 | 0.867 | 0.85  | 0.967 |
| ('primary_small', 'gemma', 'single_fact')     | 0.867 | 0.95  | 0.983 | 0.983 |
| ('primary_small', 'gemma', 'time_comparison') | 0.617 | 0.8   | 0.767 | 0.867 |
| ('primary_small', 'gemma', 'unanswerable')    | 0.733 | 0.6   | 1     | 0.733 |
| ('primary_small', 'haiku', 'coverage_gap')    | 0.4   | 1     | 0     | 1     |
| ('primary_small', 'haiku', 'multi_dim')       | 0.717 | 0.983 | 0.933 | 0.9   |
| ('primary_small', 'haiku', 'ratio_derived')   | 0.35  | 0.917 | 0.95  | 0.917 |
| ('primary_small', 'haiku', 'single_fact')     | 0.633 | 0.967 | 1     | 1     |
| ('primary_small', 'haiku', 'time_comparison') | 0.2   | 0.967 | 0.75  | 0.85  |
| ('primary_small', 'haiku', 'unanswerable')    | 1     | 1     | 1     | 1     |
| ('secondary', 'astra', 'coverage_gap')        | 0.6   | 1     | 0     | 1     |
| ('secondary', 'astra', 'multi_dim')           | 0.85  | 1     | 1     | 1     |
| ('secondary', 'astra', 'ratio_derived')       | 0.6   | 1     | 1     | 1     |
| ('secondary', 'astra', 'single_fact')         | 0.85  | 1     | 1     | 1     |
| ('secondary', 'astra', 'time_comparison')     | 0.5   | 0.95  | 1     | 1     |
| ('secondary', 'astra', 'unanswerable')        | 1     | 1     | 1     | 1     |

## Accuracy in repetition 1 only (comparable across models with different numbers of repetitions; descriptive)

|                            |     A |     B |     C |     D |
|:---------------------------|------:|------:|------:|------:|
| ('primary', 'opus')        | 0.556 | 1     | 0.944 | 1     |
| ('primary', 'qwen4')       | 0.444 | 0.978 | 0.878 | 0.967 |
| ('primary', 'sol')         | 0.567 | 0.989 | 0.933 | 1     |
| ('primary_small', 'gemma') | 0.744 | 0.867 | 0.811 | 0.922 |
| ('primary_small', 'haiku') | 0.467 | 0.944 | 0.856 | 0.933 |
| ('secondary', 'astra')     | 0.711 | 0.989 | 0.944 | 1     |

## Stability (share of questions with the same outcome in all repetitions)

|                                 |   share_identical_outcomes |
|:--------------------------------|---------------------------:|
| ('primary', 'opus', 'A')        |                      0.978 |
| ('primary', 'opus', 'B')        |                      1     |
| ('primary', 'opus', 'C')        |                      0.978 |
| ('primary', 'opus', 'D')        |                      1     |
| ('primary', 'qwen4', 'A')       |                      0.856 |
| ('primary', 'qwen4', 'B')       |                      0.956 |
| ('primary', 'qwen4', 'C')       |                      0.856 |
| ('primary', 'qwen4', 'D')       |                      0.933 |
| ('primary', 'sol', 'A')         |                      1     |
| ('primary', 'sol', 'B')         |                      1     |
| ('primary', 'sol', 'C')         |                      0.989 |
| ('primary', 'sol', 'D')         |                      1     |
| ('primary_small', 'gemma', 'A') |                      0.622 |
| ('primary_small', 'gemma', 'B') |                      0.833 |
| ('primary_small', 'gemma', 'C') |                      0.822 |
| ('primary_small', 'gemma', 'D') |                      0.833 |
| ('primary_small', 'haiku', 'A') |                      0.911 |
| ('primary_small', 'haiku', 'B') |                      0.944 |
| ('primary_small', 'haiku', 'C') |                      0.867 |
| ('primary_small', 'haiku', 'D') |                      0.833 |

Models with one repetition (astra): no stability measure; at question level, majority and strict both equal the single run.

## Router decisions in condition D (runs)

|                                                     |   fallback_sql |   semantic_layer |
|:----------------------------------------------------|---------------:|-----------------:|
| ('primary', 'opus', 'in semantic layer')            |              0 |              240 |
| ('primary', 'opus', 'not in semantic layer')        |             30 |                0 |
| ('primary', 'qwen4', 'in semantic layer')           |              8 |              232 |
| ('primary', 'qwen4', 'not in semantic layer')       |             28 |                2 |
| ('primary', 'sol', 'in semantic layer')             |              0 |              240 |
| ('primary', 'sol', 'not in semantic layer')         |             30 |                0 |
| ('primary_small', 'gemma', 'in semantic layer')     |             12 |              228 |
| ('primary_small', 'gemma', 'not in semantic layer') |             30 |                0 |
| ('primary_small', 'haiku', 'in semantic layer')     |              8 |              232 |
| ('primary_small', 'haiku', 'not in semantic layer') |             30 |                0 |
| ('secondary', 'astra', 'in semantic layer')         |              0 |               80 |
| ('secondary', 'astra', 'not in semantic layer')     |             10 |                0 |
