# List of Changes after Freeze

## 2026-12-30: `scripts/audit.py` added

- **Reason**: draws the audit sample of Section 6 (sample sizes and seed as fixed there) and calculates
  the agreement. The automatic outcome is hidden during the audit. Effect on runs and evaluation:
  none. Main results known at this time: no.

## 2027-01-01: Error text saved behind compiled SQL

- Happy new year!
- **Finding:** The manual audit found 2 runs with the automatic outcome "error"
  although the model's request was correct. A search through all 5,760 runs found
  3 affected runs: `R20|C|astra|1`, `R08|D|opus|1`, `T10|C|qwen4|1`.
  No technical fault without SQL was found.
- **Cause:** `harness/metricflow.py` read the normal and the error output of
  MetricFlow together. A Python error message was therefore saved behind the
  complete SQL, and the database rejected it (`syntax error near "Traceback"`).
  Trigger: MetricFlow could not rename its log file while a parallel run had it
  open, which is the most likely cause. The models did not cause the fault.
  It can only occur in conditions C and D.
- **Change:** `harness/evaluate.py` cuts off the error text before the SQL is
  executed. `harness/metricflow.py` reads the SQL only from the normal output.
  `scripts/audit.py` uses the same correction. The correction applies to every run
  that contains the error text, whatever its outcome.
- **Unchanged:** run files, model answers, prompts, questions, comparison rules,
  and analysis plan. No model was called again.
- **Test:** 640 pilot runs with the fault inserted into two of them: the corrected
  evaluation is identical to the evaluation without the fault.
- **Effect:** outcomes of the 3 runs before: error; after: correct. The other 5,757
  runs are unchanged.
- **Audit agreement:** before 96.7 %, after 100%. The sample is the same.
- **Results known at this time:** outcomes of the audited runs: yes; results of
  analyze.py: no.

## 2027-01-01: Two planned scripts added after the freeze

- **Change:** `analysis/splits.py` added. The freeze protocol names both,
  but it was missing in the commit freeze-v1.
- **Content:** unchanged since 2026-12-29, before the main runs.
- **Effect:** none on runs, evaluation, and hypothesis tests. The splits are
  descriptive.
- **Results known at this time:** outcomes of the audited runs: yes; results of
  analyze.py: no.
