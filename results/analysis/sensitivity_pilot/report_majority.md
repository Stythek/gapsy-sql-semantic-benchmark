# Analysis report (level: majority) - SENSITIVITY ANALYSIS

Primary models: confirmatory accuracy tests of H1 to H3 and H5 (family 1) and silent-error tests of H4 (family 3). Small primary models: confirmatory accuracy test of H6a (family 2) and silent-error test of H6b (family 4). Secondary models: exploratory analysis.

Sensitivity analysis (descriptive): 8 questions left out because a second reading explains their wrong answers: M04, M15, R04, R15, S05, S12, T03, T05. Compare with the confirmatory results in results/analysis/.

## Run-level accuracy (Wilson 95% CI), tokens, latency, cost

| role          | model   | condition   |   repetitions |   runs |   correct |   accuracy |   ci_low |   ci_high |   mean_input_tokens |   mean_output_tokens |   mean_latency_s |   cost_usd |
|:--------------|:--------|:------------|--------------:|-------:|----------:|-----------:|---------:|----------:|--------------------:|---------------------:|-----------------:|-----------:|
| primary       | opus    | A           |             3 |    246 |       140 |      0.569 |    0.507 |     0.629 |            3034.78  |              221.841 |            2.287 |      4.078 |
| primary       | opus    | B           |             3 |    246 |       246 |      1     |    0.985 |     1     |            4021.78  |              199.622 |            2.759 |      4.94  |
| primary       | opus    | C           |             3 |    246 |       229 |      0.931 |    0.892 |     0.956 |            1485.78  |              134.077 |            1.692 |      2.122 |
| primary       | opus    | D           |             3 |    246 |       246 |      1     |    0.985 |     1     |            1975.63  |              150.313 |            1.965 |      2.684 |
| primary       | qwen4   | A           |             3 |    246 |       108 |      0.439 |    0.378 |     0.502 |            1792.67  |              331.443 |            4.061 |      0.056 |
| primary       | qwen4   | B           |             3 |    246 |       241 |      0.98  |    0.953 |     0.991 |            2352.67  |              251.919 |            3.198 |      0.057 |
| primary       | qwen4   | C           |             3 |    246 |       211 |      0.858 |    0.809 |     0.896 |            1050.67  |              340.008 |            4.026 |      0.046 |
| primary       | qwen4   | D           |             3 |    246 |       239 |      0.972 |    0.942 |     0.986 |            1385.09  |              360     |            4.352 |      0.052 |
| primary       | sol     | A           |             3 |    246 |       141 |      0.573 |    0.511 |     0.633 |            1600.35  |              135.715 |            2.767 |      1.121 |
| primary       | sol     | B           |             3 |    246 |       243 |      0.988 |    0.965 |     0.996 |            2146.35  |              121.695 |            2.589 |      1.355 |
| primary       | sol     | C           |             3 |    246 |       230 |      0.935 |    0.897 |     0.96  |             967.354 |               91.813 |            2.242 |      0.702 |
| primary       | sol     | D           |             3 |    246 |       246 |      1     |    0.985 |     1     |            1228.66  |              100.191 |            2.516 |      0.851 |
| primary_small | gemma   | A           |             3 |    246 |       166 |      0.675 |    0.614 |     0.73  |            2036.73  |             2498.15  |           23.787 |      0     |
| primary_small | gemma   | B           |             3 |    246 |       206 |      0.837 |    0.786 |     0.878 |            2719.73  |             1926.18  |           18.67  |      0     |
| primary_small | gemma   | C           |             3 |    246 |       204 |      0.829 |    0.777 |     0.871 |            1090.73  |             1790.64  |           17.424 |      0     |
| primary_small | gemma   | D           |             3 |    246 |       225 |      0.915 |    0.873 |     0.943 |            1554.79  |             2228.3   |           21.483 |      0     |
| primary_small | haiku   | A           |             3 |    246 |       125 |      0.508 |    0.446 |     0.57  |            3034.78  |              599.48  |            2.879 |      0.148 |
| primary_small | haiku   | B           |             3 |    246 |       236 |      0.959 |    0.927 |     0.978 |            4021.78  |              523.398 |            2.496 |      0.163 |
| primary_small | haiku   | C           |             3 |    246 |       212 |      0.862 |    0.813 |     0.899 |            1485.78  |              381.301 |            2.338 |      0.083 |
| primary_small | haiku   | D           |             3 |    246 |       228 |      0.927 |    0.887 |     0.953 |            2106.52  |              452.695 |            2.707 |      0.108 |
| secondary     | astra   | A           |             1 |     82 |        57 |      0.695 |    0.589 |     0.784 |            1600.35  |              118.305 |            2.87  |      1.438 |
| secondary     | astra   | B           |             1 |     82 |        81 |      0.988 |    0.934 |     0.998 |            2146.35  |              111.512 |            2.784 |      1.774 |
| secondary     | astra   | C           |             1 |     82 |        77 |      0.939 |    0.865 |     0.974 |             967.354 |               94.122 |            2.547 |      0.943 |
| secondary     | astra   | D           |             1 |     82 |        82 |      1     |    0.955 |     1     |            1228.66  |              100.061 |            2.835 |      1.134 |

## Cost per model (list prices from the configuration)

|                            |   runs |   cost_usd |   mean_cost_per_run |
|:---------------------------|-------:|-----------:|--------------------:|
| ('primary', 'opus')        |    984 |    13.8225 |              0.014  |
| ('primary', 'qwen4')       |    984 |     0.2108 |              0.0002 |
| ('primary', 'sol')         |    984 |     4.0294 |              0.0041 |
| ('primary_small', 'gemma') |    984 |     0      |              0      |
| ('primary_small', 'haiku') |    984 |     0.5027 |              0.0005 |
| ('secondary', 'astra')     |    328 |     5.2891 |              0.0161 |

## Returned model identifiers

|                            | returned_ids       |   runs_with_other_id | served_by     |
|:---------------------------|:-------------------|---------------------:|:--------------|
| ('primary', 'opus')        | claude-opus-5-6    |                    0 |               |
| ('primary', 'qwen4')       | qwen/qwen4-35b-a3b |                    0 | Alibaba (984) |
| ('primary', 'sol')         | gpt-6.2-sol        |                    0 |               |
| ('primary_small', 'gemma') | gemma4:12b         |                    0 |               |
| ('primary_small', 'haiku') | claude-haiku-5-5   |                    0 |               |
| ('secondary', 'astra')     | gpt-6.2-astra      |                    0 |               |

## Outcome distribution (share of runs)

|                                 |   abstention |   correct |   error |   silently_wrong |
|:--------------------------------|-------------:|----------:|--------:|-----------------:|
| ('primary', 'opus', 'A')        |        0     |     0.569 |   0     |            0.431 |
| ('primary', 'opus', 'B')        |        0     |     1     |   0     |            0     |
| ('primary', 'opus', 'C')        |        0.061 |     0.931 |   0.008 |            0     |
| ('primary', 'opus', 'D')        |        0     |     1     |   0     |            0     |
| ('primary', 'qwen4', 'A')       |        0     |     0.439 |   0     |            0.561 |
| ('primary', 'qwen4', 'B')       |        0     |     0.98  |   0     |            0.02  |
| ('primary', 'qwen4', 'C')       |        0.061 |     0.858 |   0.037 |            0.045 |
| ('primary', 'qwen4', 'D')       |        0     |     0.972 |   0.008 |            0.02  |
| ('primary', 'sol', 'A')         |        0     |     0.573 |   0     |            0.427 |
| ('primary', 'sol', 'B')         |        0     |     0.988 |   0     |            0.012 |
| ('primary', 'sol', 'C')         |        0.061 |     0.935 |   0.004 |            0     |
| ('primary', 'sol', 'D')         |        0     |     1     |   0     |            0     |
| ('primary_small', 'gemma', 'A') |        0     |     0.675 |   0.004 |            0.321 |
| ('primary_small', 'gemma', 'B') |        0     |     0.837 |   0.004 |            0.159 |
| ('primary_small', 'gemma', 'C') |        0.061 |     0.829 |   0.053 |            0.057 |
| ('primary_small', 'gemma', 'D') |        0     |     0.915 |   0.008 |            0.077 |
| ('primary_small', 'haiku', 'A') |        0     |     0.508 |   0     |            0.492 |
| ('primary_small', 'haiku', 'B') |        0     |     0.959 |   0     |            0.041 |
| ('primary_small', 'haiku', 'C') |        0.061 |     0.862 |   0.028 |            0.049 |
| ('primary_small', 'haiku', 'D') |        0     |     0.927 |   0     |            0.073 |
| ('secondary', 'astra', 'A')     |        0     |     0.695 |   0     |            0.305 |
| ('secondary', 'astra', 'B')     |        0     |     0.988 |   0     |            0.012 |
| ('secondary', 'astra', 'C')     |        0.061 |     0.939 |   0     |            0     |
| ('secondary', 'astra', 'D')     |        0     |     1     |   0     |            0     |

## Accuracy by complexity class (run level)

|                                               |     A |     B |     C |     D |
|:----------------------------------------------|------:|------:|------:|------:|
| ('primary', 'opus', 'coverage_gap')           | 0.4   | 1     | 0     | 1     |
| ('primary', 'opus', 'multi_dim')              | 0.778 | 1     | 1     | 1     |
| ('primary', 'opus', 'ratio_derived')          | 0.593 | 1     | 1     | 1     |
| ('primary', 'opus', 'single_fact')            | 0.667 | 1     | 1     | 1     |
| ('primary', 'opus', 'time_comparison')        | 0.167 | 1     | 0.963 | 1     |
| ('primary', 'opus', 'unanswerable')           | 1     | 1     | 1     | 1     |
| ('primary', 'qwen4', 'coverage_gap')          | 0.4   | 0.867 | 0     | 0.867 |
| ('primary', 'qwen4', 'multi_dim')             | 0.648 | 0.981 | 0.981 | 0.981 |
| ('primary', 'qwen4', 'ratio_derived')         | 0.204 | 0.981 | 0.944 | 1     |
| ('primary', 'qwen4', 'single_fact')           | 0.593 | 0.981 | 0.981 | 1     |
| ('primary', 'qwen4', 'time_comparison')       | 0.167 | 1     | 0.778 | 0.963 |
| ('primary', 'qwen4', 'unanswerable')          | 1     | 1     | 0.8   | 0.867 |
| ('primary', 'sol', 'coverage_gap')            | 0.4   | 1     | 0     | 1     |
| ('primary', 'sol', 'multi_dim')               | 0.778 | 1     | 1     | 1     |
| ('primary', 'sol', 'ratio_derived')           | 0.556 | 1     | 1     | 1     |
| ('primary', 'sol', 'single_fact')             | 0.722 | 1     | 1     | 1     |
| ('primary', 'sol', 'time_comparison')         | 0.167 | 0.944 | 0.981 | 1     |
| ('primary', 'sol', 'unanswerable')            | 1     | 1     | 1     | 1     |
| ('primary_small', 'gemma', 'coverage_gap')    | 0.667 | 1     | 0     | 0.933 |
| ('primary_small', 'gemma', 'multi_dim')       | 0.685 | 0.796 | 0.889 | 0.889 |
| ('primary_small', 'gemma', 'ratio_derived')   | 0.574 | 0.852 | 0.87  | 0.963 |
| ('primary_small', 'gemma', 'single_fact')     | 0.852 | 0.944 | 0.981 | 0.981 |
| ('primary_small', 'gemma', 'time_comparison') | 0.574 | 0.778 | 0.759 | 0.87  |
| ('primary_small', 'gemma', 'unanswerable')    | 0.733 | 0.6   | 1     | 0.733 |
| ('primary_small', 'haiku', 'coverage_gap')    | 0.4   | 1     | 0     | 1     |
| ('primary_small', 'haiku', 'multi_dim')       | 0.741 | 0.981 | 0.944 | 0.907 |
| ('primary_small', 'haiku', 'ratio_derived')   | 0.37  | 0.907 | 0.944 | 0.907 |
| ('primary_small', 'haiku', 'single_fact')     | 0.648 | 0.963 | 1     | 1     |
| ('primary_small', 'haiku', 'time_comparison') | 0.167 | 0.963 | 0.759 | 0.852 |
| ('primary_small', 'haiku', 'unanswerable')    | 1     | 1     | 1     | 1     |
| ('secondary', 'astra', 'coverage_gap')        | 0.6   | 1     | 0     | 1     |
| ('secondary', 'astra', 'multi_dim')           | 0.889 | 1     | 1     | 1     |
| ('secondary', 'astra', 'ratio_derived')       | 0.556 | 1     | 1     | 1     |
| ('secondary', 'astra', 'single_fact')         | 0.833 | 1     | 1     | 1     |
| ('secondary', 'astra', 'time_comparison')     | 0.444 | 0.944 | 1     | 1     |
| ('secondary', 'astra', 'unanswerable')        | 1     | 1     | 1     | 1     |

## Accuracy in repetition 1 only (comparable across models with different numbers of repetitions; descriptive)

|                            |     A |     B |     C |     D |
|:---------------------------|------:|------:|------:|------:|
| ('primary', 'opus')        | 0.561 | 1     | 0.939 | 1     |
| ('primary', 'qwen4')       | 0.451 | 0.976 | 0.866 | 0.976 |
| ('primary', 'sol')         | 0.573 | 0.988 | 0.927 | 1     |
| ('primary_small', 'gemma') | 0.732 | 0.854 | 0.805 | 0.927 |
| ('primary_small', 'haiku') | 0.476 | 0.939 | 0.854 | 0.951 |
| ('secondary', 'astra')     | 0.695 | 0.988 | 0.939 | 1     |

## Stability (share of questions with the same outcome in all repetitions)

|                                 |   share_identical_outcomes |
|:--------------------------------|---------------------------:|
| ('primary', 'opus', 'A')        |                      0.988 |
| ('primary', 'opus', 'B')        |                      1     |
| ('primary', 'opus', 'C')        |                      0.976 |
| ('primary', 'opus', 'D')        |                      1     |
| ('primary', 'qwen4', 'A')       |                      0.841 |
| ('primary', 'qwen4', 'B')       |                      0.951 |
| ('primary', 'qwen4', 'C')       |                      0.854 |
| ('primary', 'qwen4', 'D')       |                      0.939 |
| ('primary', 'sol', 'A')         |                      1     |
| ('primary', 'sol', 'B')         |                      1     |
| ('primary', 'sol', 'C')         |                      0.988 |
| ('primary', 'sol', 'D')         |                      1     |
| ('primary_small', 'gemma', 'A') |                      0.622 |
| ('primary_small', 'gemma', 'B') |                      0.817 |
| ('primary_small', 'gemma', 'C') |                      0.854 |
| ('primary_small', 'gemma', 'D') |                      0.829 |
| ('primary_small', 'haiku', 'A') |                      0.915 |
| ('primary_small', 'haiku', 'B') |                      0.939 |
| ('primary_small', 'haiku', 'C') |                      0.878 |
| ('primary_small', 'haiku', 'D') |                      0.841 |

Models with one repetition (astra): no stability measure; at question level, majority and strict both equal the single run.

## Router decisions in condition D (runs)

|                                                     |   fallback_sql |   semantic_layer |
|:----------------------------------------------------|---------------:|-----------------:|
| ('primary', 'opus', 'in semantic layer')            |              0 |              216 |
| ('primary', 'opus', 'not in semantic layer')        |             30 |                0 |
| ('primary', 'qwen4', 'in semantic layer')           |              7 |              209 |
| ('primary', 'qwen4', 'not in semantic layer')       |             28 |                2 |
| ('primary', 'sol', 'in semantic layer')             |              0 |              216 |
| ('primary', 'sol', 'not in semantic layer')         |             30 |                0 |
| ('primary_small', 'gemma', 'in semantic layer')     |             12 |              204 |
| ('primary_small', 'gemma', 'not in semantic layer') |             30 |                0 |
| ('primary_small', 'haiku', 'in semantic layer')     |              8 |              208 |
| ('primary_small', 'haiku', 'not in semantic layer') |             30 |                0 |
| ('secondary', 'astra', 'in semantic layer')         |              0 |               72 |
| ('secondary', 'astra', 'not in semantic layer')     |             10 |                0 |

Tests and the following tables: the 72 questions inside the semantic layer (in_sl = 1); coverage-gap and unanswerable questions are described above.

## Family 1, primary models: confirmatory accuracy tests of H1 to H3 and H5

Models: opus, qwen4, sol. Exact McNemar contrasts, Holm-corrected over all contrasts of the primary models (one family). diff_pp = accuracy of the first minus the second condition, with Newcombe 95% CI.

| role    | model   |   repetitions | test                  |   n_questions |   statistic |   p_raw |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   p_holm | inference                 |
|:--------|:--------|--------------:|:----------------------|--------------:|------------:|--------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|---------:|:--------------------------|
| primary | opus    |             3 | Cochran's Q (A,B,C,D) |            72 |     96      |    0    |      nan |            nan |             nan |         nan |  nan      |    nan      |     nan      |      nan | sensitivity (descriptive) |
| primary | opus    |             3 | McNemar B vs A        |            72 |      0      |    0    |       40 |             32 |               0 |           0 |   44.4444 |     32.4202 |      55.9126 |        0 | sensitivity (descriptive) |
| primary | opus    |             3 | McNemar C vs B        |            72 |      0      |    1    |       72 |              0 |               0 |           0 |    0      |     -5.0651 |       5.0651 |        1 | sensitivity (descriptive) |
| primary | opus    |             3 | McNemar C vs A        |            72 |      0      |    0    |       40 |             32 |               0 |           0 |   44.4444 |     32.4202 |      55.9126 |        0 | sensitivity (descriptive) |
| primary | opus    |             3 | McNemar D vs C        |            72 |      0      |    1    |       72 |              0 |               0 |           0 |    0      |     -5.0651 |       5.0651 |        1 | sensitivity (descriptive) |
| primary | qwen4   |             3 | Cochran's Q (A,B,C,D) |            72 |    123.8    |    0    |      nan |            nan |             nan |         nan |  nan      |    nan      |     nan      |      nan | sensitivity (descriptive) |
| primary | qwen4   |             3 | McNemar B vs A        |            72 |      0      |    0    |       28 |             44 |               0 |           0 |   61.1111 |     48.5004 |      71.5343 |        0 | sensitivity (descriptive) |
| primary | qwen4   |             3 | McNemar C vs B        |            72 |      0      |    0.25 |       69 |              0 |               3 |           0 |   -4.1667 |    -11.5493 |       1.5919 |        1 | sensitivity (descriptive) |
| primary | qwen4   |             3 | McNemar C vs A        |            72 |      0      |    0    |       28 |             41 |               0 |           3 |   56.9444 |     43.8422 |      67.4668 |        0 | sensitivity (descriptive) |
| primary | qwen4   |             3 | McNemar D vs C        |            72 |      0      |    0.25 |       69 |              3 |               0 |           0 |    4.1667 |     -1.5919 |      11.5493 |        1 | sensitivity (descriptive) |
| primary | sol     |             3 | Cochran's Q (A,B,C,D) |            72 |     93.1237 |    0    |      nan |            nan |             nan |         nan |  nan      |    nan      |     nan      |      nan | sensitivity (descriptive) |
| primary | sol     |             3 | McNemar B vs A        |            72 |      0      |    0    |       40 |             31 |               0 |           1 |   43.0556 |     30.6464 |      54.5655 |        0 | sensitivity (descriptive) |
| primary | sol     |             3 | McNemar C vs B        |            72 |      0      |    1    |       71 |              1 |               0 |           0 |    1.3889 |     -3.8037 |       7.4566 |        1 | sensitivity (descriptive) |
| primary | sol     |             3 | McNemar C vs A        |            72 |      0      |    0    |       40 |             32 |               0 |           0 |   44.4444 |     32.4202 |      55.9126 |        0 | sensitivity (descriptive) |
| primary | sol     |             3 | McNemar D vs C        |            72 |      0      |    1    |       72 |              0 |               0 |           0 |    0      |     -5.0651 |       5.0651 |        1 | sensitivity (descriptive) |

## Family 2, small primary models: confirmatory accuracy test of H6a

Models: gemma, haiku. The same contrasts for the small, low-cost models, Holm-corrected within this family only (separately from family 1). They show whether the condition differences also hold for such models; whether they are larger than for the primary models is answered descriptively below.

| role          | model   |   repetitions | test                  |   n_questions |   statistic |   p_raw |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   p_holm | inference                 |
|:--------------|:--------|--------------:|:----------------------|--------------:|------------:|--------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|---------:|:--------------------------|
| primary_small | gemma   |             3 | Cochran's Q (A,B,C,D) |            72 |     25.1739 |  0      |      nan |            nan |             nan |         nan |  nan      |    nan      |     nan      | nan      | sensitivity (descriptive) |
| primary_small | gemma   |             3 | McNemar B vs A        |            72 |      0      |  0.002  |       52 |             10 |               0 |          10 |   13.8889 |      5.4605 |      22.9023 |   0.0098 | sensitivity (descriptive) |
| primary_small | gemma   |             3 | McNemar C vs B        |            72 |      4      |  0.5488 |       58 |              7 |               4 |           3 |    4.1667 |     -5.6432 |      14.2053 |   1      | sensitivity (descriptive) |
| primary_small | gemma   |             3 | McNemar C vs A        |            72 |      1      |  0.001  |       51 |             14 |               1 |           6 |   18.0556 |      7.9533 |      28.5409 |   0.0059 | sensitivity (descriptive) |
| primary_small | gemma   |             3 | McNemar D vs C        |            72 |      0      |  0.25   |       65 |              3 |               0 |           4 |    4.1667 |     -1.9073 |      11.5076 |   1      | sensitivity (descriptive) |
| primary_small | haiku   |             3 | Cochran's Q (A,B,C,D) |            72 |     78.9153 |  0      |      nan |            nan |             nan |         nan |  nan      |    nan      |     nan      | nan      | sensitivity (descriptive) |
| primary_small | haiku   |             3 | McNemar B vs A        |            72 |      0      |  0      |       35 |             34 |               0 |           3 |   47.2222 |     34.5592 |      58.3712 |   0      | sensitivity (descriptive) |
| primary_small | haiku   |             3 | McNemar C vs B        |            72 |      2      |  0.2891 |       63 |              2 |               6 |           1 |   -5.5556 |    -14.8466 |       3.1205 |   1      | sensitivity (descriptive) |
| primary_small | haiku   |             3 | McNemar C vs A        |            72 |      0      |  0      |       35 |             30 |               0 |           7 |   41.6667 |     29.265  |      52.5874 |   0      | sensitivity (descriptive) |
| primary_small | haiku   |             3 | McNemar D vs C        |            72 |      2      |  0.6875 |       63 |              4 |               2 |           3 |    2.7778 |     -5.1504 |      11.167  |   1      | sensitivity (descriptive) |

## Secondary models: exploratory tests

Models: astra. Same tests for the secondary models (including an optional model if it was run). p_holm is adjusted within the secondary models only and is descriptive: these results generate hypotheses, they do not test them. See the column repetitions: a model with one repetition is tested on single runs.

| role      | model   |   repetitions | test                  |   n_questions |   statistic |   p_raw |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   p_holm | inference                 |
|:----------|:--------|--------------:|:----------------------|--------------:|------------:|--------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|---------:|:--------------------------|
| secondary | astra   |             1 | Cochran's Q (A,B,C,D) |            72 |     66.1714 |       0 |      nan |            nan |             nan |         nan |  nan      |    nan      |     nan      |      nan | sensitivity (descriptive) |
| secondary | astra   |             1 | McNemar B vs A        |            72 |      0      |       0 |       49 |             22 |               0 |           1 |   30.5556 |     19.4212 |      42.008  |        0 | sensitivity (descriptive) |
| secondary | astra   |             1 | McNemar C vs B        |            72 |      0      |       1 |       71 |              1 |               0 |           0 |    1.3889 |     -3.8037 |       7.4566 |        1 | sensitivity (descriptive) |
| secondary | astra   |             1 | McNemar C vs A        |            72 |      0      |       0 |       49 |             23 |               0 |           0 |   31.9444 |     21.0735 |      43.3923 |        0 | sensitivity (descriptive) |
| secondary | astra   |             1 | McNemar D vs C        |            72 |      0      |       1 |       72 |              0 |               0 |           0 |    0      |     -5.0651 |       5.0651 |        1 | sensitivity (descriptive) |

## Families 3 and 4, silent errors: confirmatory tests of H4 (primary models) and H6b (small primary models)

A question counts as silently wrong for a model and condition if it was silently wrong in at least half of the repetitions. Exact McNemar tests for C vs A and C vs B on this yes/no value; the cells count questions (1 = silently wrong). rate_first and rate_second are the shares of silently wrong answers; diff_pp < 0 means fewer silent errors under the first condition, as H4 and H6b predict. Holm-corrected per role, separately from the accuracy tests: family 3 for the primary models (H4), family 4 for the small primary models (H6b); descriptive for the secondary models.

| role          | model   |   repetitions | test                          |   n_questions |   a_both |   b_only_first |   c_only_second |   d_neither |   rate_first |   rate_second |   diff_pp |   ci_low_pp |   ci_high_pp |   statistic |   p_raw |   p_holm | inference                 |
|:--------------|:--------|--------------:|:------------------------------|--------------:|---------:|---------------:|----------------:|------------:|-------------:|--------------:|----------:|------------:|-------------:|------------:|--------:|---------:|:--------------------------|
| primary       | opus    |             3 | McNemar silently wrong C vs A |            72 |        0 |              0 |              32 |          40 |       0      |        0.4444 |  -44.4444 |    -55.9126 |     -32.4202 |           0 |  0      |   0      | sensitivity (descriptive) |
| primary       | opus    |             3 | McNemar silently wrong C vs B |            72 |        0 |              0 |               0 |          72 |       0      |        0      |    0      |     -5.0651 |       5.0651 |           0 |  1      |   1      | sensitivity (descriptive) |
| primary       | qwen4   |             3 | McNemar silently wrong C vs A |            72 |        0 |              0 |              44 |          28 |       0      |        0.6111 |  -61.1111 |    -71.5343 |     -48.5004 |           0 |  0      |   0      | sensitivity (descriptive) |
| primary       | qwen4   |             3 | McNemar silently wrong C vs B |            72 |        0 |              0 |               0 |          72 |       0      |        0      |    0      |     -5.0651 |       5.0651 |           0 |  1      |   1      | sensitivity (descriptive) |
| primary       | sol     |             3 | McNemar silently wrong C vs A |            72 |        0 |              0 |              32 |          40 |       0      |        0.4444 |  -44.4444 |    -55.9126 |     -32.4202 |           0 |  0      |   0      | sensitivity (descriptive) |
| primary       | sol     |             3 | McNemar silently wrong C vs B |            72 |        0 |              0 |               1 |          71 |       0      |        0.0139 |   -1.3889 |     -7.4566 |       3.8037 |           0 |  1      |   1      | sensitivity (descriptive) |
| primary_small | gemma   |             3 | McNemar silently wrong C vs A |            72 |        3 |              0 |              17 |          52 |       0.0417 |        0.2778 |  -23.6111 |    -34.4978 |     -13.5422 |           0 |  0      |   0      | sensitivity (descriptive) |
| primary_small | gemma   |             3 | McNemar silently wrong C vs B |            72 |        2 |              1 |               8 |          61 |       0.0417 |        0.1389 |   -9.7222 |    -19.3296 |      -1.1957 |           1 |  0.0391 |   0.0781 | sensitivity (descriptive) |
| primary_small | haiku   |             3 | McNemar silently wrong C vs A |            72 |        3 |              0 |              34 |          35 |       0.0417 |        0.5139 |  -47.2222 |    -58.3712 |     -34.5592 |           0 |  0      |   0      | sensitivity (descriptive) |
| primary_small | haiku   |             3 | McNemar silently wrong C vs B |            72 |        1 |              2 |               2 |          67 |       0.0417 |        0.0417 |    0      |     -7.5321 |       7.5321 |           2 |  1      |   1      | sensitivity (descriptive) |
| secondary     | astra   |             1 | McNemar silently wrong C vs A |            72 |        0 |              0 |              23 |          49 |       0      |        0.3194 |  -31.9444 |    -43.3923 |     -21.0735 |           0 |  0      |   0      | exploratory               |
| secondary     | astra   |             1 | McNemar silently wrong C vs B |            72 |        0 |              0 |               1 |          71 |       0      |        0.0139 |   -1.3889 |     -7.4566 |       3.8037 |           0 |  1      |   1      | exploratory               |

## Condition effects by model and role (question level, descriptive)

Accuracy per condition and the differences in percentage points. The rows "(mean of role)" average the models of a role with equal weight; comparing them (for example diff_C-A_pp of primary_small against primary) shows whether the semantic layer helps the small models more. No test: the intervals per model are in the test tables above.

| role          | model          |   n_questions |   accuracy_A |   accuracy_B |   accuracy_C |   accuracy_D |   diff_B-A_pp |   diff_C-B_pp |   diff_C-A_pp |   diff_D-C_pp |
|:--------------|:---------------|--------------:|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|--------------:|--------------:|
| primary       | opus           |            72 |        0.556 |        1     |        1     |        1     |        44.444 |         0     |        44.444 |         0     |
| primary       | qwen4          |            72 |        0.389 |        1     |        0.958 |        1     |        61.111 |        -4.167 |        56.944 |         4.167 |
| primary       | sol            |            72 |        0.556 |        0.986 |        1     |        1     |        43.056 |         1.389 |        44.444 |         0     |
| primary       | (mean of role) |           nan |        0.5   |        0.995 |        0.986 |        1     |        49.537 |        -0.926 |        48.611 |         1.389 |
| primary_small | gemma          |            72 |        0.722 |        0.861 |        0.903 |        0.944 |        13.889 |         4.167 |        18.056 |         4.167 |
| primary_small | haiku          |            72 |        0.486 |        0.958 |        0.903 |        0.931 |        47.222 |        -5.556 |        41.667 |         2.778 |
| primary_small | (mean of role) |           nan |        0.604 |        0.91  |        0.903 |        0.938 |        30.556 |        -0.694 |        29.861 |         3.472 |
| secondary     | astra          |            72 |        0.681 |        0.986 |        1     |        1     |        30.556 |         1.389 |        31.944 |         0     |
| secondary     | (mean of role) |           nan |        0.681 |        0.986 |        1     |        1     |        30.556 |         1.389 |        31.944 |         0     |

## Planned comparisons across models (exploratory)

Pairs from analysis.cross_comparisons in the configuration, compared on the same questions with the exact McNemar test. diff_pp = accuracy of the first minus the second pair. p_holm is adjusted over these comparisons and is descriptive.

| comparison         |   n_questions |   accuracy_first |   accuracy_second |   a_both |   b_only_first |   c_only_second |   d_neither |   diff_pp |   ci_low_pp |   ci_high_pp |   statistic |   p_raw |   p_holm |
|:-------------------|--------------:|-----------------:|------------------:|---------:|---------------:|----------------:|------------:|----------:|------------:|-------------:|------------:|--------:|---------:|
| haiku C vs opus A  |            72 |           0.9028 |            0.5556 |       39 |             26 |               1 |           6 |   34.7222 |     22.2381 |      46.1393 |           1 |       0 |        0 |
| gemma C vs qwen4 A |            72 |           0.9028 |            0.3889 |       27 |             38 |               1 |           6 |   51.3889 |     37.5999 |      62.3838 |           1 |       0 |        0 |
