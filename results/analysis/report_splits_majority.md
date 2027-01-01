# Splits by properties of the questions (level: majority)

Descriptive, no tests. Accuracy = share of the in-scope questions of the group; diff = difference in percentage points. The groups are small and contain different questions, so a difference between two groups can also come from their difficulty. Compare the differences between the conditions (for example diff_C-B_pp), not the accuracies.

## question_origin

| group        | role          | model          |   n_questions |   accuracy_A |   accuracy_B |   accuracy_C |   accuracy_D |   diff_B-A_pp |   diff_C-B_pp |   diff_C-A_pp |   diff_D-C_pp |
|:-------------|:--------------|:---------------|--------------:|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|--------------:|--------------:|
| ai_adapted   | primary       | opus           |            44 |        0.591 |        1     |        1     |        1     |        40.909 |         0     |        40.909 |         0     |
| ai_adapted   | primary       | qwen4          |            44 |        0.477 |        1     |        1     |        0.977 |        52.273 |         0     |        52.273 |        -2.273 |
| ai_adapted   | primary       | sol            |            44 |        0.614 |        0.977 |        1     |        1     |        36.364 |         2.273 |        38.636 |         0     |
| ai_adapted   | primary       | (mean of role) |            44 |        0.561 |        0.992 |        1     |        0.992 |        43.182 |         0.758 |        43.939 |        -0.758 |
| ai_adapted   | primary_small | gemma          |            44 |        0.795 |        0.909 |        0.955 |        0.977 |        11.364 |         4.545 |        15.909 |         2.273 |
| ai_adapted   | primary_small | haiku          |            44 |        0.545 |        0.977 |        0.909 |        0.909 |        43.182 |        -6.818 |        36.364 |         0     |
| ai_adapted   | primary_small | (mean of role) |            44 |        0.67  |        0.943 |        0.932 |        0.943 |        27.273 |        -1.136 |        26.136 |         1.136 |
| ai_adapted   | secondary     | astra          |            44 |        0.818 |        0.977 |        1     |        1     |        15.909 |         2.273 |        18.182 |         0     |
| ai_adapted   | secondary     | (mean of role) |            44 |        0.818 |        0.977 |        1     |        1     |        15.909 |         2.273 |        18.182 |         0     |
| ai_candidate | primary       | opus           |            24 |        0.542 |        1     |        1     |        1     |        45.833 |         0     |        45.833 |         0     |
| ai_candidate | primary       | qwen4          |            24 |        0.333 |        1     |        0.917 |        1     |        66.667 |        -8.333 |        58.333 |         8.333 |
| ai_candidate | primary       | sol            |            24 |        0.542 |        1     |        1     |        1     |        45.833 |         0     |        45.833 |         0     |
| ai_candidate | primary       | (mean of role) |            24 |        0.472 |        1     |        0.972 |        1     |        52.778 |        -2.778 |        50     |         2.778 |
| ai_candidate | primary_small | gemma          |            24 |        0.75  |        0.833 |        0.917 |        0.917 |         8.333 |         8.333 |        16.667 |         0     |
| ai_candidate | primary_small | haiku          |            24 |        0.375 |        0.958 |        0.875 |        1     |        58.333 |        -8.333 |        50     |        12.5   |
| ai_candidate | primary_small | (mean of role) |            24 |        0.562 |        0.896 |        0.896 |        0.958 |        33.333 |        -0     |        33.333 |         6.25  |
| ai_candidate | secondary     | astra          |            24 |        0.583 |        1     |        1     |        1     |        41.667 |         0     |        41.667 |         0     |
| ai_candidate | secondary     | (mean of role) |            24 |        0.583 |        1     |        1     |        1     |        41.667 |         0     |        41.667 |         0     |
| own          | primary       | opus           |            12 |        0.417 |        1     |        1     |        1     |        58.333 |         0     |        58.333 |         0     |
| own          | primary       | qwen4          |            12 |        0.167 |        1     |        0.917 |        1     |        83.333 |        -8.333 |        75     |         8.333 |
| own          | primary       | sol            |            12 |        0.333 |        1     |        1     |        1     |        66.667 |         0     |        66.667 |         0     |
| own          | primary       | (mean of role) |            12 |        0.306 |        1     |        0.972 |        1     |        69.444 |        -2.778 |        66.667 |         2.778 |
| own          | primary_small | gemma          |            12 |        0.583 |        0.833 |        0.75  |        0.917 |        25     |        -8.333 |        16.667 |        16.667 |
| own          | primary_small | haiku          |            12 |        0.417 |        0.917 |        0.917 |        0.917 |        50     |         0     |        50     |         0     |
| own          | primary_small | (mean of role) |            12 |        0.5   |        0.875 |        0.833 |        0.917 |        37.5   |        -4.167 |        33.333 |         8.333 |
| own          | secondary     | astra          |            12 |        0.5   |        1     |        1     |        1     |        50     |         0     |        50     |         0     |
| own          | secondary     | (mean of role) |            12 |        0.5   |        1     |        1     |        1     |        50     |         0     |        50     |         0     |

## wording

| group      | role          | model          |   n_questions |   accuracy_A |   accuracy_B |   accuracy_C |   accuracy_D |   diff_B-A_pp |   diff_C-B_pp |   diff_C-A_pp |   diff_D-C_pp |
|:-----------|:--------------|:---------------|--------------:|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|--------------:|--------------:|
| label      | primary       | opus           |            46 |        0.435 |        1     |        1     |        1     |        56.522 |         0     |        56.522 |         0     |
| label      | primary       | qwen4          |            46 |        0.239 |        1     |        0.935 |        0.978 |        76.087 |        -6.522 |        69.565 |         4.348 |
| label      | primary       | sol            |            46 |        0.435 |        0.978 |        1     |        1     |        54.348 |         2.174 |        56.522 |         0     |
| label      | primary       | (mean of role) |            46 |        0.37  |        0.993 |        0.978 |        0.993 |        62.319 |        -1.449 |        60.87  |         1.449 |
| label      | primary_small | gemma          |            46 |        0.717 |        0.891 |        0.913 |        0.935 |        17.391 |         2.174 |        19.565 |         2.174 |
| label      | primary_small | haiku          |            46 |        0.348 |        0.957 |        0.913 |        0.978 |        60.87  |        -4.348 |        56.522 |         6.522 |
| label      | primary_small | (mean of role) |            46 |        0.533 |        0.924 |        0.913 |        0.957 |        39.13  |        -1.087 |        38.043 |         4.348 |
| label      | secondary     | astra          |            46 |        0.587 |        0.978 |        1     |        1     |        39.13  |         2.174 |        41.304 |         0     |
| label      | secondary     | (mean of role) |            46 |        0.587 |        0.978 |        1     |        1     |        39.13  |         2.174 |        41.304 |         0     |
| paraphrase | primary       | opus           |            34 |        0.706 |        1     |        1     |        1     |        29.412 |         0     |        29.412 |         0     |
| paraphrase | primary       | qwen4          |            34 |        0.588 |        1     |        1     |        1     |        41.176 |         0     |        41.176 |         0     |
| paraphrase | primary       | sol            |            34 |        0.706 |        1     |        1     |        1     |        29.412 |         0     |        29.412 |         0     |
| paraphrase | primary       | (mean of role) |            34 |        0.667 |        1     |        1     |        1     |        33.333 |         0     |        33.333 |         0     |
| paraphrase | primary_small | gemma          |            34 |        0.794 |        0.853 |        0.912 |        0.971 |         5.882 |         5.882 |        11.765 |         5.882 |
| paraphrase | primary_small | haiku          |            34 |        0.647 |        0.971 |        0.882 |        0.882 |        32.353 |        -8.824 |        23.529 |         0     |
| paraphrase | primary_small | (mean of role) |            34 |        0.721 |        0.912 |        0.897 |        0.926 |        19.118 |        -1.471 |        17.647 |         2.941 |
| paraphrase | secondary     | astra          |            34 |        0.853 |        1     |        1     |        1     |        14.706 |         0     |        14.706 |         0     |
| paraphrase | secondary     | (mean of role) |            34 |        0.853 |        1     |        1     |        1     |        14.706 |         0     |        14.706 |         0     |

## revenue_term

| group   | role          | model          |   n_questions |   accuracy_A |   accuracy_B |   accuracy_C |   accuracy_D |   diff_B-A_pp |   diff_C-B_pp |   diff_C-A_pp |   diff_D-C_pp |
|:--------|:--------------|:---------------|--------------:|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|--------------:|--------------:|
| no      | primary       | opus           |            41 |        0.951 |        1     |        1     |        1     |         4.878 |         0     |         4.878 |         0     |
| no      | primary       | qwen4          |            41 |        0.756 |        1     |        1     |        1     |        24.39  |         0     |        24.39  |         0     |
| no      | primary       | sol            |            41 |        0.927 |        1     |        1     |        1     |         7.317 |         0     |         7.317 |         0     |
| no      | primary       | (mean of role) |            41 |        0.878 |        1     |        1     |        1     |        12.195 |         0     |        12.195 |         0     |
| no      | primary_small | gemma          |            41 |        0.78  |        0.854 |        0.927 |        0.976 |         7.317 |         7.317 |        14.634 |         4.878 |
| no      | primary_small | haiku          |            41 |        0.854 |        0.976 |        0.976 |        0.976 |        12.195 |         0     |        12.195 |         0     |
| no      | primary_small | (mean of role) |            41 |        0.817 |        0.915 |        0.951 |        0.976 |         9.756 |         3.659 |        13.415 |         2.439 |
| no      | secondary     | astra          |            41 |        0.902 |        1     |        1     |        1     |         9.756 |         0     |         9.756 |         0     |
| no      | secondary     | (mean of role) |            41 |        0.902 |        1     |        1     |        1     |         9.756 |         0     |         9.756 |         0     |
| yes     | primary       | opus           |            39 |        0.128 |        1     |        1     |        1     |        87.179 |         0     |        87.179 |         0     |
| yes     | primary       | qwen4          |            39 |        0     |        1     |        0.923 |        0.974 |       100     |        -7.692 |        92.308 |         5.128 |
| yes     | primary       | sol            |            39 |        0.154 |        0.974 |        1     |        1     |        82.051 |         2.564 |        84.615 |         0     |
| yes     | primary       | (mean of role) |            39 |        0.094 |        0.991 |        0.974 |        0.991 |        89.744 |        -1.709 |        88.034 |         1.709 |
| yes     | primary_small | gemma          |            39 |        0.718 |        0.897 |        0.897 |        0.923 |        17.949 |         0     |        17.949 |         2.564 |
| yes     | primary_small | haiku          |            39 |        0.077 |        0.949 |        0.821 |        0.897 |        87.179 |       -12.821 |        74.359 |         7.692 |
| yes     | primary_small | (mean of role) |            39 |        0.397 |        0.923 |        0.859 |        0.91  |        52.564 |        -6.41  |        46.154 |         5.128 |
| yes     | secondary     | astra          |            39 |        0.487 |        0.974 |        1     |        1     |        48.718 |         2.564 |        51.282 |         0     |
| yes     | secondary     | (mean of role) |            39 |        0.487 |        0.974 |        1     |        1     |        48.718 |         2.564 |        51.282 |         0     |
