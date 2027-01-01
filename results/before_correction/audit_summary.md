# Manual audit

Agreement: 88 of 91 audited runs (96.7%).

| Group | Automatic outcome | Runs in total | Audited | Agree |
|---|---|---:|---:|---:|
| primary | correct | 2,763 | 15 | 15 |
| primary | silently_wrong | 416 | 15 | 15 |
| primary | error | 16 | 15 | 13 |
| primary | abstention | 45 | 15 | 15 |
| primary_small | correct | 1,767 | 6 | 6 |
| primary_small | silently_wrong | 338 | 6 | 6 |
| primary_small | error | 25 | 6 | 6 |
| primary_small | abstention | 30 | 6 | 6 |
| secondary | correct | 327 | 2 | 2 |
| secondary | silently_wrong | 27 | 2 | 2 |
| secondary | error | 1 | 1 | 0 |
| secondary | abstention | 5 | 2 | 2 |

Estimated share of right automatic outcomes among all runs (each outcome weighted by how often it occurs, because rare outcomes are over-represented in the sample):

- primary: 99.9%
- primary_small: 100.0%
- secondary: 99.7%

## Disagreements (3)

- 10: `T10|C|qwen4|1`, automatic error, manual correct. SL SQL compile error - group-by for metric_time missing (error after execution of query)
- 67: `R08|D|opus|1`, automatic error, manual correct. SL request seems correct, but it returned an error
- 70: `R20|C|astra|1`, automatic error, manual correct. SL request seems correct, but it returned an error
