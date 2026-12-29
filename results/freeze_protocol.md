# Freeze protocol

Version of 29 December 2026. All rules are decided. `[FILL]` marks a value that only exists on the author's computer; the main runs start only when none is left.

## 1 Purpose and frozen state

This protocol fixes the experiment before the main runs: questions, conditions, models, evaluation, and analysis. It shows which tests were planned before the main results were known. After the tag `freeze-v1`, a change needs an entry in `results/protocol_changes.md` (date, change, reason, effect, and whether results were already known).

| Item | Value |
| --- | --- |
| Date of the freeze | 2026-12-29 |
| Commit with the frozen files | 06727faf145d904575025e51024d9a2bd1972fe09b840f0f1e0fe8538e463720 |
| Tag | `freeze-v1`, set on the commit that contains this protocol |
| Software | Python 3.13; exact versions in `pyproject.toml` and `uv.lock`, installed packages in `results/environment.txt` |
| Main database, SHA-256 | `data/tpcds.duckdb`: CBA889AE99767F476CB60FC9D8FBEE7D7445C23C1C2983CEEE41DF793B3497E0 |
| Perturbed database, SHA-256 | `data/perturbed/tpcds.duckdb`: 8AFAB1034C9FEE72265BE811C267E0CDC0D4EC358452A629343B365C4658027C |

**Frozen files.** The commit hash covers every file in Git: if one file changes, the hash changes. `git ls-tree -r freeze-v1` lists the hash of each file. These files determine the results:

| Part | Files |
| --- | --- |
| Configuration | `config/experiment.yaml`, `config/ambiguity_review.yaml` (threshold in Section 7.4) |
| Questions and reference answers | `questions/questions.csv` |
| Prompts | `prompts/condition_A.md`, `condition_B.md`, `condition_C.md`; context blocks from `harness/context.py` |
| Semantic layer | `dbt_project/` (without `target/` and `logs/`) |
| Runs and evaluation | `harness/`; checks: `scripts/check_run_formats.py`, `scripts/check_cached_answers.py` |
| Analysis | `analysis/analyze.py`, `analysis/splits.py` (Section 7.5) |
| Data | `scripts/generate_data.py`, `scripts/make_perturbed.py` |
| Environment | `pyproject.toml`, `uv.lock`, `.python-version` |

The databases are not in Git, so their checksums are listed above.

## 2 Research questions and hypotheses

| ID | Research question |
| --- | --- |
| RQ1 | How does execution accuracy differ between direct text-to-SQL, context-grounded text-to-SQL, and semantic-layer querying, and how does the difference depend on question complexity? |
| RQ2 | How are the failures of each strategy distributed among silently wrong answers, explicit errors, and abstentions? |
| RQ3 | How do the strategies behave on questions outside the modelled scope, and to what extent does a hybrid router recover this coverage without losing accuracy on questions inside it? |

| ID | Hypothesis | RQ | Models |
| --- | --- | --- | --- |
| H1 | B is more accurate than A. | RQ1 | primary |
| H2 | C is more accurate than B. | RQ1 | primary |
| H3 | C is more accurate than A; the advantage grows with complexity. | RQ1 | primary |
| H4 | C produces fewer silently wrong answers than A and B. | RQ2 | primary |
| H5 | D answers coverage-gap questions that C cannot and does not differ from C inside the scope. | RQ3 | primary |
| H6a | The accuracy differences of H1 to H3 and H5 also hold for small, low-cost models. | RQ1, RQ3 | small primary |
| H6b | C also produces fewer silently wrong answers than A and B for the small models. | RQ2 | small primary |

## 3 Experiment

**Design.** Every model answers every question under every condition (within-subject design). 90 questions × 4 conditions × 3 repetitions = 1,080 runs for each of the five main models. Astra has one repetition (360 runs). Total: **5,760 runs**.

**Data.** TPC-DS, scale factor 1, six tables: `store_sales`, `date_dim`, `item`, `customer`, `store`, `promotion`. The second (perturbed) database has the same structure but changed values: amounts × 0.5 to 1.5, quantities ± 2, about 10 % of the sales lines deleted, about 20 % moved to another store, about 20 % of the items given another category. It exposes queries that are correct only by coincidence.

**Semantic layer.** 14 metrics and 8 dimensions plus time, compiled by MetricFlow 0.214.0. Left out on purpose: store city, number of store employees, holiday flag, customer birth year, item colour.

| Condition | The model receives | The model returns | SQL written by |
| --- | --- | --- | --- |
| A | table structure | SQL | model |
| B | table structure and business definitions as text | SQL | model |
| C | list of metrics and dimensions | request in JSON | MetricFlow |
| D | first C; if this gives no SQL (refusal, unreadable request, or compile error), then B | JSON or SQL | MetricFlow or model |

All conditions receive the same question text and the same notes on the values stored in the data. The rule on sales without a value (they form no group of their own) has the same content everywhere. D decides before the SQL is executed, so a wrong result does not trigger the fallback.

**Questions.** The final set after two rounds of the ambiguity review:

| Class | Questions | Role |
| --- | ---: | --- |
| single_fact, multi_dim, time_comparison, ratio_derived | 20 each, 80 in total | inside the semantic layer ("in scope"); basis of all tests |
| coverage_gap | 5 | answerable from the tables, not through the semantic layer; descriptive |
| unanswerable | 5 | a refusal is correct; descriptive |

All in-scope questions ask about 2000 to 2002, because MetricFlow 0.214 moves earlier start dates to 1 January 2000 without a message. The ten pilot questions stay in the set.

## 4 Models

| Alias | Role | Identifier | Access | Settings | Price per million tokens, input / output (USD) | Repetitions |
| --- | --- | --- | --- | --- | ---: | ---: |
| `opus` | primary | `claude-opus-5-6` | Anthropic API | effort medium, max_tokens 16,000 | 4.00 / 20.00 | 3 |
| `sol` | primary | `gpt-6.2-sol` | OpenAI API | reasoning effort medium | 2.00 / 10.00 | 3 |
| `qwen4` | primary | `qwen/qwen4-35b-a3b` | OpenRouter, host Alibaba only, no other host allowed | reasoning on | 0.06 / 0.36 | 3 |
| `haiku` | small primary | `claude-haiku-5-5` | Anthropic API | effort medium, max_tokens 16,000 | 0.10 / 0.50 | 3 |
| `gemma` | small primary | `gemma4:12b` (Q4_K_M) | local, Ollama | thinking on, context 16,384 tokens | 0 / 0 | 3 |
| `astra` | secondary (exploratory) | `gpt-6.2-astra` | OpenAI API | reasoning effort medium | 8.00 / 40.00 | 1 |

- Each call sends one message with the complete prompt, without a system prompt from the harness and without earlier messages. No temperature is set; the provider's default applies. The three repetitions capture the variation.
- Local environment of Gemma: Ollama version `0.40.21`, model ID `6114515d63c1` (from `ollama list`), graphics card `NVIDIA GeForce RTX 4070 Ti 12 GB`.
- Astra takes part because the projected total cost (USD 26.46) is below the limit of USD 150 set before the pilot. Gemma keeps three repetitions because it needs 22.5 s per run on average (limit: about 60 s). Pilot accuracy played no part in either decision.

## 5 Execution of the runs

1. The runs are shuffled with the seed 20261207 and stored in `results/runs_<model>.jsonl`, one line per run, with the returned model identifier, the host (OpenRouter), the tokens, and the time.
2. Only technical failures (`api_error`: network, rate limit, provider error) are repeated, with the same command, until every run has an answer. Every answer counts as it is, also if it is cut off, unusable, or refused.
3. During the runs, only completeness, technical failures, model identifiers, and cost are checked. `harness.evaluate` and `analyze.py` start after all 5,760 runs are complete.
4. Every answer is generated anew. The harness stores no answers; it only skips runs that are already in `results/runs_<model>.jsonl`, so the pilot files are moved away first. Anthropic and OpenAI do not return stored answers. OpenRouter can do so, but only if a request asks for it, and the harness does not. After the runs, `scripts/check_cached_answers.py` checks this (old runs, answers without tokens, unusually fast answers).
5. If a provider changes or withdraws a model during the runs, the runs stop, and the solution is recorded in `results/protocol_changes.md` before any evaluation.

```bash
uv run python -m harness.run_experiment --models primary --workers 4
uv run python -m harness.run_experiment --models haiku --workers 4
uv run python -m harness.run_experiment --models gemma --workers 1
uv run python -m harness.run_experiment --models astra --workers 4
```

## 6 Evaluation

**Outcome of a run.** The SQL is executed on both databases (limits: 30 s and 10,000 rows per query; 120 s for compiling a request).

| Outcome | Meaning |
| --- | --- |
| correct | same result as the reference SQL on both databases; for unanswerable questions: the model declined |
| silently wrong | a result is returned, but it is wrong on at least one database, or an unanswerable question was answered |
| error | no SQL in the answer, a compile error, an SQL error, or a limit exceeded |
| abstention | the model declined an answerable question |

An answer with the agreed refusal marker (`CANNOT_ANSWER` or `"cannot_answer"`) always counts as a refusal, even if it also contains SQL. In C, a refusal of a coverage-gap question is the expected behaviour, but it is not counted as correct.

**Comparison with the reference result** (`harness/compare.py`):

- **Rows:** the number of rows must be the same. Their order counts only for the four questions that ask for an order (M03, M04, M08, R06).
- **Columns:** all columns of the reference must be present. Names and order are ignored, and up to six extra columns are allowed.
- **Numbers:** compared after rounding, to six decimals below 10 and to two decimals from 10 on. Floating-point numbers also match if they differ by at most 0.0001 %.
- **Text and dates:** upper and lower case must match. A timestamp at midnight equals the date. An empty value equals only an empty value.

**Manual audit.** The author checks a random sample of the automatic outcomes (seed 20261207): 60 runs of the primary models (15 per outcome), 24 of the small primary models (6 per outcome), and 8 of Astra (2 per outcome). If an outcome occurs less often, all its runs are checked. The agreement is reported. If a comparison rule turns out to be systematically wrong, it is corrected once for all conditions, all runs are evaluated again, and both results are reported.

**Secondary measures.** Tokens, cost, time of the model call (without compiling), and modelling effort in hours. Cost means tokens × list price of Section 4, without discounts or surcharges for prompt caching (a provider reuses the processed prompt, not the answer), so the invoices can differ.

## 7 Analysis plan

### 7.1 Unit and tests

- **Unit:** the question, because repeated runs of one question are not independent. A question counts as correct for a model and condition if at least two of three runs are correct (majority). It counts as silently wrong if at least two of three runs are silently wrong. For Astra, the single run counts.
- **Basis:** the 80 in-scope questions.
- **Overview per model:** Cochran's Q (does at least one of the four conditions differ?). It decides no hypothesis.
- **Main test:** exact McNemar test, two-sided. It compares two conditions using only the questions on which they disagree.
- **Effect size:** difference in percentage points with the 95 % interval of Newcombe (1998, method 10).

### 7.2 Families of tests

Each family has its own Holm correction, which makes the tests stricter the more of them there are. Significance level: 5 % per family.

| Family | Hypotheses | Models | Measure | Comparisons | Tests |
| ---: | --- | --- | --- | --- | ---: |
| 1 | H1, H2, H3, H5 | `opus`, `sol`, `qwen4` | correct | B–A, C–B, C–A, D–C | 12 |
| 2 | H6a | `haiku`, `gemma` | correct | B–A, C–B, C–A, D–C | 8 |
| 3 | H4 | `opus`, `sol`, `qwen4` | silently wrong | C–A, C–B | 6 |
| 4 | H6b | `haiku`, `gemma` | silently wrong | C–A, C–B | 4 |

Four families raise the chance of at least one false positive in the whole thesis. This is accepted, because each family answers its own hypotheses, and it is named as a limitation.

### 7.3 When a hypothesis counts as supported

- **Per model and comparison:** the Holm-adjusted p-value is below 0.05 and the difference has the predicted sign. A significant difference with the opposite sign contradicts the hypothesis. Everything else is "not demonstrated", never "equal".
- **Over all models of a family:** a hypothesis is *supported* if this holds for every model of the family, *partly supported* if it holds for at least one model and none contradicts it, *not supported* if it holds for none, and *mixed* if models contradict each other. H4, H6a, and H6b are judged separately for each comparison.
- **H5 inside the scope:** a non-significant test does not show that D and C are equal. Therefore a margin of 10 percentage points (8 of 80 questions) is set. D has *no relevant loss of accuracy* if the lower end of the 95 % interval of D–C is above −10 points. If D is significantly better than C, this is reported as a gain; the wording "does not differ" is then not met, but RQ3 ("without losing accuracy") is.
- **H5 outside the scope:** described only: correct answers of C and D on the five coverage-gap questions, and the routes taken by D.
- **H3, second part (complexity):** described only: the difference C–A per class.

### 7.4 Sensitivity analyses (descriptive)

They show whether the conclusions depend on a single choice. The results of Section 7.2 remain the main results.

1. **Strict rule:** a question counts as correct only if all three runs are correct, and as silently wrong if at least one run is (`--level strict`).
2. **Per run:** every run counts separately, tables only (`--level run`).
3. **Without ambiguous questions:** the author checks every question for which at least 50 % of all runs are silently wrong. Questions whose wrong answers are explained by a genuine second reading are left out (`ambiguity_review.py posthoc`, then `analyze.py --exclude`). A question that is only difficult stays in.
4. **Without the pilot questions:** the tests of Section 7.2 are calculated a second time on the same main runs, but without S05, S12, M04, M15, T03, T05, R04, and R15 (72 questions left). No model is called again. Reason: the prompts and one comparison rule were changed because of errors on exactly these questions, so they could fit them better than the other 72. If both calculations lead to the same conclusions, the changes did not decide the result. Analyses 3 and 4 write to the same folder (`results/analysis/sensitivity/`), so the first result is renamed before the second is computed.

### 7.5 Descriptive and exploratory analyses

- Accuracy per model and condition with 95 % intervals (Wilson); distribution of the four outcomes; accuracy per class; routes of D; stability over the repetitions; tokens, time, and cost.
- Do the small models gain more? Mean of the condition differences per model group, without a test.
- Does a small model with the semantic layer reach a large model without it? Haiku in C against Opus in A, and Gemma in C against Qwen4 in A.
- Astra: the same tests as in Section 7.2, reported as patterns. Compared with Sol only on repetition 1.
- Further splits (`analysis/splits.py`): accuracy per condition by (a) origin of the question (24 drafted by AI, 44 adapted, 12 own), (b) wording (46 with the business term, 34 paraphrased), and (c) need for the definition of "revenue" (39 questions name it or a ratio built on it, 41 do not). Reasons: (a) questions drafted by AI may favour the Claude models, (b) business terms may favour C, (c) in pilot round 4, every wrong answer in A used another column for revenue. The groups contain different questions, so only the differences between the conditions are compared, not the levels.

Any other analysis is labelled "not planned".

### 7.6 What the tests can and cannot show

- With 80 questions, a true difference of 15 percentage points is found with a probability of about 73 %, a difference of 10 points with about 45 % (own simulation for family 1).
- If B answers almost all questions correctly, H2 cannot be demonstrated: after the Holm correction, C must be correct on about 8 questions on which B is wrong, and never the other way round.

## 8 What was known before the freeze

The hypotheses and the four families were set by 18 December, before the pilot, and have not changed since. The pilot (28 and 29 December, 10 questions, 2,330 runs; `results/pilot_log.md`) showed the following results, which are not used for the tests:

| Round 4, five main models | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| Correct runs of 120, in-scope questions | 63 | 117 | 115 | 116 |

These points were changed or set after pilot results were known:

| Change | Possible effect |
| --- | --- |
| Rule for sales without a value added in C and worded in the same way in A and B (F1, F4, D9) | removes a technical disadvantage of C, then of A and B |
| `count(distinct ...)` instead of `count_distinct` in the definitions of B (F2) | helps only B and the fallback of D |
| Rule for dates in filters added in C (F3, D7) | helps only C and D; Gemma rose from 10 to 25 of 30 correct runs in C, so it matters for H6a |
| Tolerance for floating-point numbers (D8) | helps mainly A, B, and the fallback of D; two answers of Gemma in A count as correct only because of it |
| Rules added in this protocol on 29 December: verdict over all models, margin for H5 (7.3), analysis without the pilot questions (7.4), further splits (7.5) | none on the runs; set before the main runs, but with knowledge of the pilot |

The prompts, definitions, and comparison rules are those of pilot round 4. No further changes were made to improve results (D10).

**Use of AI.** This protocol and the analysis scripts were drafted with Claude Opus 5.6, which is also the tested model `opus`. The decisions are the author's.

## 9 Checks on the day of the freeze

| Check | Expected | Result |
| --- | --- | --- |
| `git diff --stat 3e7d8f96 HEAD -- config prompts questions harness analysis dbt_project` | no change since pilot round 4, except comments and the new file `analysis/splits.py` | no diff |
| `uv run python scripts/check_questions.py` | `0 question(s) need attention` | 0 questions needed attention |
| `uv run python scripts/check_ties.py` | no ties | no ties found |
| `uv run mf validate-configs` (in `dbt_project/`) | no errors | no errors |
| Seven wordings of 28 December read once more: `uv run python scripts/ambiguity_review.py recheck S08 S13 S15 T15 R09 R10 R17` | no genuine second reading | no second reading identified |
| Model identifiers and list prices on the providers' websites | as in Section 4 | confirmed |
| `results/` contains no `runs_*.jsonl` (pilot files are in `results/pilot/`) | none | `results/` contains no pilot files  |