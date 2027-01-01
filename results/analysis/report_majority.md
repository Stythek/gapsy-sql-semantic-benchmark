# Analysis report (level: majority)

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

Tests and the following tables: the 80 questions inside the semantic layer (in_sl = 1); coverage-gap and unanswerable questions are described above.

## Family 1, primary models: confirmatory accuracy tests of H1 to H3 and H5

Models: opus, qwen4, sol. Exact McNemar contrasts, Holm-corrected over all contrasts of the primary models (one family). diff_pp = accuracy of the first minus the second condition, with Newcombe 95% CI.

| role    | model   |   repetitions | test                  |   n_questions |   statistic |   p_raw |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   p_holm | inference                |
|:--------|:--------|--------------:|:----------------------|--------------:|------------:|--------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|---------:|:-------------------------|
| primary | opus    |             3 | Cochran's Q (A,B,C,D) |            80 |     108     |   0     |      nan |            nan |             nan |         nan |    nan    |    nan      |     nan      |      nan | confirmatory (H1-H3, H5) |
| primary | opus    |             3 | McNemar B vs A        |            80 |       0     |   0     |       44 |             36 |               0 |           0 |     45    |     33.615  |      55.8805 |        0 | confirmatory (H1-H3, H5) |
| primary | opus    |             3 | McNemar C vs B        |            80 |       0     |   1     |       80 |              0 |               0 |           0 |      0    |     -4.5818 |       4.5818 |        1 | confirmatory (H1-H3, H5) |
| primary | opus    |             3 | McNemar C vs A        |            80 |       0     |   0     |       44 |             36 |               0 |           0 |     45    |     33.615  |      55.8805 |        0 | confirmatory (H1-H3, H5) |
| primary | opus    |             3 | McNemar D vs C        |            80 |       0     |   1     |       80 |              0 |               0 |           0 |      0    |     -4.5818 |       4.5818 |        1 | confirmatory (H1-H3, H5) |
| primary | qwen4   |             3 | Cochran's Q (A,B,C,D) |            80 |     135.795 |   0     |      nan |            nan |             nan |         nan |    nan    |    nan      |     nan      |      nan | confirmatory (H1-H3, H5) |
| primary | qwen4   |             3 | McNemar B vs A        |            80 |       0     |   0     |       31 |             49 |               0 |           0 |     61.25 |     49.3742 |      71.1754 |        0 | confirmatory (H1-H3, H5) |
| primary | qwen4   |             3 | McNemar C vs B        |            80 |       0     |   0.25  |       77 |              0 |               3 |           0 |     -3.75 |    -10.4547 |       1.4535 |        1 | confirmatory (H1-H3, H5) |
| primary | qwen4   |             3 | McNemar C vs A        |            80 |       0     |   0     |       31 |             46 |               0 |           3 |     57.5  |     45.1773 |      67.5109 |        0 | confirmatory (H1-H3, H5) |
| primary | qwen4   |             3 | McNemar D vs C        |            80 |       1     |   0.625 |       76 |              3 |               1 |           0 |      2.5  |     -3.5741 |       9.3058 |        1 | confirmatory (H1-H3, H5) |
| primary | sol     |             3 | Cochran's Q (A,B,C,D) |            80 |     105.11  |   0     |      nan |            nan |             nan |         nan |    nan    |    nan      |     nan      |      nan | confirmatory (H1-H3, H5) |
| primary | sol     |             3 | McNemar B vs A        |            80 |       0     |   0     |       44 |             35 |               0 |           1 |     43.75 |     32.0223 |      54.6675 |        0 | confirmatory (H1-H3, H5) |
| primary | sol     |             3 | McNemar C vs B        |            80 |       0     |   1     |       79 |              1 |               0 |           0 |      1.25 |     -3.4459 |       6.7463 |        1 | confirmatory (H1-H3, H5) |
| primary | sol     |             3 | McNemar C vs A        |            80 |       0     |   0     |       44 |             36 |               0 |           0 |     45    |     33.615  |      55.8805 |        0 | confirmatory (H1-H3, H5) |
| primary | sol     |             3 | McNemar D vs C        |            80 |       0     |   1     |       80 |              0 |               0 |           0 |      0    |     -4.5818 |       4.5818 |        1 | confirmatory (H1-H3, H5) |

## Family 2, small primary models: confirmatory accuracy test of H6a

Models: gemma, haiku. The same contrasts for the small, low-cost models, Holm-corrected within this family only (separately from family 1). They show whether the condition differences also hold for such models; whether they are larger than for the primary models is answered descriptively below.

| role          | model   |   repetitions | test                  |   n_questions |   statistic |   p_raw |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   p_holm | inference          |
|:--------------|:--------|--------------:|:----------------------|--------------:|------------:|--------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|---------:|:-------------------|
| primary_small | gemma   |             3 | Cochran's Q (A,B,C,D) |            80 |     25.1739 |  0      |      nan |            nan |             nan |         nan |    nan    |    nan      |     nan      | nan      | confirmatory (H6a) |
| primary_small | gemma   |             3 | McNemar B vs A        |            80 |      0      |  0.002  |       60 |             10 |               0 |          10 |     12.5  |      4.8814 |      20.8423 |   0.0098 | confirmatory (H6a) |
| primary_small | gemma   |             3 | McNemar C vs B        |            80 |      4      |  0.5488 |       66 |              7 |               4 |           3 |      3.75 |     -5.1246 |      12.8835 |   0.9062 | confirmatory (H6a) |
| primary_small | gemma   |             3 | McNemar C vs A        |            80 |      1      |  0.001  |       59 |             14 |               1 |           6 |     16.25 |      7.1303 |      25.9443 |   0.0059 | confirmatory (H6a) |
| primary_small | gemma   |             3 | McNemar D vs C        |            80 |      0      |  0.25   |       73 |              3 |               0 |           4 |      3.75 |     -1.7587 |      10.4543 |   0.75   | confirmatory (H6a) |
| primary_small | haiku   |             3 | Cochran's Q (A,B,C,D) |            80 |     90.0882 |  0      |      nan |            nan |             nan |         nan |    nan    |    nan      |     nan      | nan      | confirmatory (H6a) |
| primary_small | haiku   |             3 | McNemar B vs A        |            80 |      0      |  0      |       38 |             39 |               0 |           3 |     48.75 |     36.7487 |      59.3123 |   0      | confirmatory (H6a) |
| primary_small | haiku   |             3 | McNemar C vs B        |            80 |      2      |  0.1797 |       70 |              2 |               7 |           1 |     -6.25 |    -15.0064 |       1.8481 |   0.7188 | confirmatory (H6a) |
| primary_small | haiku   |             3 | McNemar C vs A        |            80 |      1      |  0      |       37 |             35 |               1 |           7 |     42.5  |     30.0954 |      53.2539 |   0      | confirmatory (H6a) |
| primary_small | haiku   |             3 | McNemar D vs C        |            80 |      2      |  0.4531 |       70 |              5 |               2 |           3 |      3.75 |     -3.6938 |      11.7646 |   0.9062 | confirmatory (H6a) |

## Secondary models: exploratory tests

Models: astra. Same tests for the secondary models (including an optional model if it was run). p_holm is adjusted within the secondary models only and is descriptive: these results generate hypotheses, they do not test them. See the column repetitions: a model with one repetition is tested on single runs.

| role      | model   |   repetitions | test                  |   n_questions |   statistic |   p_raw |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   p_holm | inference   |
|:----------|:--------|--------------:|:----------------------|--------------:|------------:|--------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|---------:|:------------|
| secondary | astra   |             1 | Cochran's Q (A,B,C,D) |            80 |     69.1644 |       0 |      nan |            nan |             nan |         nan |    nan    |    nan      |     nan      |      nan | exploratory |
| secondary | astra   |             1 | McNemar B vs A        |            80 |      0      |       0 |       56 |             23 |               0 |           1 |     28.75 |     18.4919 |      39.5168 |        0 | exploratory |
| secondary | astra   |             1 | McNemar C vs B        |            80 |      0      |       1 |       79 |              1 |               0 |           0 |      1.25 |     -3.4459 |       6.7463 |        1 | exploratory |
| secondary | astra   |             1 | McNemar C vs A        |            80 |      0      |       0 |       56 |             24 |               0 |           0 |     30    |     19.9583 |      40.7682 |        0 | exploratory |
| secondary | astra   |             1 | McNemar D vs C        |            80 |      0      |       1 |       80 |              0 |               0 |           0 |      0    |     -4.5818 |       4.5818 |        1 | exploratory |

## Families 3 and 4, silent errors: confirmatory tests of H4 (primary models) and H6b (small primary models)

A question counts as silently wrong for a model and condition if it was silently wrong in at least half of the repetitions. Exact McNemar tests for C vs A and C vs B on this yes/no value; the cells count questions (1 = silently wrong). rate_first and rate_second are the shares of silently wrong answers; diff_pp < 0 means fewer silent errors under the first condition, as H4 and H6b predict. Holm-corrected per role, separately from the accuracy tests: family 3 for the primary models (H4), family 4 for the small primary models (H6b); descriptive for the secondary models.

| role          | model   |   repetitions | test                          |   n_questions |   a_both |   b_only_first |   c_only_second |   d_neither |   rate_first |   rate_second |   diff_pp |   ci_low_pp |   ci_high_pp |   statistic |   p_raw |   p_holm | inference          |
|:--------------|:--------|--------------:|:------------------------------|--------------:|---------:|---------------:|----------------:|------------:|-------------:|--------------:|----------:|------------:|-------------:|------------:|--------:|---------:|:-------------------|
| primary       | opus    |             3 | McNemar silently wrong C vs A |            80 |        0 |              0 |              36 |          44 |       0      |        0.45   |    -45    |    -55.8805 |     -33.615  |           0 |  0      |   0      | confirmatory (H4)  |
| primary       | opus    |             3 | McNemar silently wrong C vs B |            80 |        0 |              0 |               0 |          80 |       0      |        0      |      0    |     -4.5818 |       4.5818 |           0 |  1      |   1      | confirmatory (H4)  |
| primary       | qwen4   |             3 | McNemar silently wrong C vs A |            80 |        0 |              0 |              49 |          31 |       0      |        0.6125 |    -61.25 |    -71.1754 |     -49.3742 |           0 |  0      |   0      | confirmatory (H4)  |
| primary       | qwen4   |             3 | McNemar silently wrong C vs B |            80 |        0 |              0 |               0 |          80 |       0      |        0      |      0    |     -4.5818 |       4.5818 |           0 |  1      |   1      | confirmatory (H4)  |
| primary       | sol     |             3 | McNemar silently wrong C vs A |            80 |        0 |              0 |              36 |          44 |       0      |        0.45   |    -45    |    -55.8805 |     -33.615  |           0 |  0      |   0      | confirmatory (H4)  |
| primary       | sol     |             3 | McNemar silently wrong C vs B |            80 |        0 |              0 |               1 |          79 |       0      |        0.0125 |     -1.25 |     -6.7463 |       3.4459 |           0 |  1      |   1      | confirmatory (H4)  |
| primary_small | gemma   |             3 | McNemar silently wrong C vs A |            80 |        3 |              0 |              17 |          60 |       0.0375 |        0.25   |    -21.25 |    -31.3623 |     -12.1464 |           0 |  0      |   0      | confirmatory (H6b) |
| primary_small | gemma   |             3 | McNemar silently wrong C vs B |            80 |        2 |              1 |               8 |          69 |       0.0375 |        0.125  |     -8.75 |    -17.536  |      -1.0537 |           1 |  0.0391 |   0.0781 | confirmatory (H6b) |
| primary_small | haiku   |             3 | McNemar silently wrong C vs A |            80 |        3 |              1 |              39 |          37 |       0.05   |        0.525  |    -47.5  |    -58.3682 |     -34.8145 |           1 |  0      |   0      | confirmatory (H6b) |
| primary_small | haiku   |             3 | McNemar silently wrong C vs B |            80 |        1 |              3 |               2 |          74 |       0.05   |        0.0375 |      1.25 |     -5.8127 |       8.5745 |           2 |  1      |   1      | confirmatory (H6b) |
| secondary     | astra   |             1 | McNemar silently wrong C vs A |            80 |        0 |              0 |              24 |          56 |       0      |        0.3    |    -30    |    -40.7682 |     -19.9583 |           0 |  0      |   0      | exploratory        |
| secondary     | astra   |             1 | McNemar silently wrong C vs B |            80 |        0 |              0 |               1 |          79 |       0      |        0.0125 |     -1.25 |     -6.7463 |       3.4459 |           0 |  1      |   1      | exploratory        |

## Condition effects by model and role (question level, descriptive)

Accuracy per condition and the differences in percentage points. The rows "(mean of role)" average the models of a role with equal weight; comparing them (for example diff_C-A_pp of primary_small against primary) shows whether the semantic layer helps the small models more. No test: the intervals per model are in the test tables above.

| role          | model          |   n_questions |   accuracy_A |   accuracy_B |   accuracy_C |   accuracy_D |   diff_B-A_pp |   diff_C-B_pp |   diff_C-A_pp |   diff_D-C_pp |
|:--------------|:---------------|--------------:|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|--------------:|--------------:|
| primary       | opus           |            80 |        0.55  |        1     |        1     |        1     |        45     |         0     |        45     |         0     |
| primary       | qwen4          |            80 |        0.388 |        1     |        0.962 |        0.988 |        61.25  |        -3.75  |        57.5   |         2.5   |
| primary       | sol            |            80 |        0.55  |        0.988 |        1     |        1     |        43.75  |         1.25  |        45     |         0     |
| primary       | (mean of role) |           nan |        0.496 |        0.996 |        0.987 |        0.996 |        50     |        -0.833 |        49.167 |         0.833 |
| primary_small | gemma          |            80 |        0.75  |        0.875 |        0.912 |        0.95  |        12.5   |         3.75  |        16.25  |         3.75  |
| primary_small | haiku          |            80 |        0.475 |        0.962 |        0.9   |        0.938 |        48.75  |        -6.25  |        42.5   |         3.75  |
| primary_small | (mean of role) |           nan |        0.612 |        0.919 |        0.906 |        0.944 |        30.625 |        -1.25  |        29.375 |         3.75  |
| secondary     | astra          |            80 |        0.7   |        0.988 |        1     |        1     |        28.75  |         1.25  |        30     |         0     |
| secondary     | (mean of role) |           nan |        0.7   |        0.988 |        1     |        1     |        28.75  |         1.25  |        30     |         0     |

## Planned comparisons across models (exploratory)

Pairs from analysis.cross_comparisons in the configuration, compared on the same questions with the exact McNemar test. diff_pp = accuracy of the first minus the second pair. p_holm is adjusted over these comparisons and is descriptive.

| comparison         |   n_questions |   accuracy_first |   accuracy_second |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   statistic |   p_raw |   p_holm |
|:-------------------|--------------:|-----------------:|------------------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|------------:|--------:|---------:|
| haiku C vs opus A  |            80 |           0.9    |            0.55   |       42 |             30 |               2 |           6 |      35   |     22.6377 |      46.1841 |           2 |       0 |        0 |
| gemma C vs qwen4 A |            80 |           0.9125 |            0.3875 |       30 |             43 |               1 |           6 |      52.5 |     39.5434 |      62.9197 |           1 |       0 |        0 |
