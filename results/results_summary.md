# Results of the main runs: summary and checks

Status of 1 January 2027, after the correction of the evaluation (see `results/protocol_changes.md`). Source: the reports of `analyze.py` and `splits.py` in `results/analysis/`. Observations for Chapters 4 and 5, not thesis text. Drafted with Claude Opus 5.6.

## 1 Accuracy (80 in-scope questions, majority of three runs)

| Model | A | B | C | D |
|---|---:|---:|---:|---:|
| Opus | 55.0 % | 100 % | 100 % | 100 % |
| Sol | 55.0 % | 98.8 % | 100 % | 100 % |
| Qwen4 | 38.8 % | 100 % | 96.2 % | 98.8 % |
| Haiku | 47.5 % | 96.2 % | 90.0 % | 93.8 % |
| Gemma | 75.0 % | 87.5 % | 91.2 % | 95.0 % |
| Astra (one run, exploratory) | 70.0 % | 98.8 % | 100 % | 100 % |

## 2 Hypotheses (rules of the freeze protocol, Section 7.3)

Differences in percentage points, Holm-adjusted p-values.

| Hypothesis | Result per model | Verdict |
|---|---|---|
| H1: B more accurate than A | Opus +45.0, Sol +43.8, Qwen4 +61.2; all p < 0.001 | supported |
| H2: C more accurate than B | Opus 0.0, Sol +1.2, Qwen4 −3.8; all p = 1 | not supported |
| H3: C more accurate than A | Opus +45.0, Sol +45.0, Qwen4 +57.5; all p < 0.001 | supported |
| H4: fewer silently wrong answers, C against A | Opus −45.0, Sol −45.0, Qwen4 −61.2; all p < 0.001 | supported |
| H4: C against B | Opus 0.0, Sol −1.2, Qwen4 0.0; all p = 1 | not supported |
| H5: D against C inside the scope | Opus 0.0, Sol 0.0, Qwen4 +2.5; lower ends of the 95 % intervals −4.6, −4.6, −3.6 | no relevant loss (margin −10) |
| H5: coverage gaps (described) | correct runs in D: Opus 100 %, Sol 100 %, Qwen4 87 %; in C: 0 % | D closes the gaps |
| H6a: B against A | Gemma +12.5 (p = 0.010), Haiku +48.8 (p < 0.001) | supported |
| H6a: C against B | Gemma +3.8 (p = 0.91), Haiku −6.2 (p = 0.72) | not supported |
| H6a: C against A | Gemma +16.2 (p = 0.006), Haiku +42.5 (p < 0.001) | supported |
| H6a: D against C | Gemma +3.8, Haiku +3.8; lower ends −1.8, −3.7 | no relevant loss |
| H6b: C against A | Gemma −21.2, Haiku −47.5; both p < 0.001 | supported |
| H6b: C against B | Gemma −8.8 (p = 0.078, unadjusted 0.039), Haiku +1.2 (p = 1) | not supported |

## 3 Points that need care in the thesis

1. **Ceiling effect.** Opus and Qwen4 answered all 80 questions correctly in B. C could not be better for them. "Not supported" therefore does not mean that B and C are equal.
2. **Strict rule (all three runs correct).** For Qwen4, C is significantly worse than B (−13.8 points, p = 0.044), which contradicts H2 for this model. All other conclusions are the same. Report it as a sensitivity result: C was less consistent for Qwen4.
3. **One definition drives most of the effect.** On the 39 questions that need the definition of "revenue", the primary models reach 9 % in A; on the other 41 questions 88 %. The gain from A to B is 90 points in the first group and 12 in the second.
4. **Weakness of C with time questions.** Runs correct in C and B: Qwen4 78 % and 100 %, Haiku 75 % and 97 %. For both models, this explains almost the whole difference between B and C. Cause, checked with `evaluated.csv` (this analysis was **not planned** in the protocol; label it so):
   - The five growth questions (T03, T04, T08, T13, T17) cause 33 of the 74 incorrect in-scope runs in C. Correct runs of 15 on these questions, C against B: Qwen4 6 and 15, Haiku 4 and 15, Gemma 5 and 13, Opus 13 and 15, Sol 14 and 15.
   - On the other 75 questions, C and B are close: Qwen4 96.0 % and 98.7 %, Haiku 95.1 % and 95.6 %, Gemma 90.7 % and 85.8 %, Opus 100 % and 100 %, Sol 100 % and 98.7 % (share of runs).
   - 29 of the 33 visible errors in C are requests without a grouping by time, which MetricFlow requires for growth (23) and year-to-date values (6). The prompt does not say so (pilot log, O4).
   - The router repairs part of it, because such a request gives no SQL. Correct runs on the growth questions in D: Qwen4 13, Haiku 10, Gemma 8 of 15.
5. **H3, second part (complexity), described only.** The gain from A to C is largest for time comparisons (Opus, Sol) or ratios (Qwen4, Haiku, Gemma) and mostly smaller for single facts and groupings (for Gemma, only ratios stand out). But 28 of the 39 revenue questions are in these two classes, so complexity and the revenue definition cannot be separated.
6. **The router passes on the weakness of B.** Gemma refused all unanswerable questions in C, but only 73 % in D, because D falls back to B. Basis: 15 runs per condition.
7. **Gemma and the rule for periods (not planned).** In 17 runs Gemma gave the year as a number (2001) instead of the first day of the period (2001-01-01), although the prompts of A and B ask for it. The values were correct (checked on artificial data with the properties of the real data). If these runs counted as correct, Gemma's gains would no longer be significant: B against A +8.7 (p = 0.20), C against A +11.2 (p = 0.13). H6a would then be only partly supported for these two comparisons (Haiku). The planned result stays as it is; name this next to H6a.

## 4 Sensitivity and exploratory analyses

- **Without the pilot questions (72 questions):** all verdicts are the same.
- **Ambiguous questions:** no question had at least 50 % silently wrong runs, so none was left out.
- **Origin of the question:** no sign that questions drafted by AI favour the Claude models or condition C. Only 12 questions are the author's own.
- **Wording:** no sign that business terms favour C (C against B, primary models: −1.4 points with business terms, 0.0 with paraphrases).
- **Small model with semantic layer against large model without it:** Haiku in C 90.0 % against Opus in A 55.0 %; Gemma in C 91.2 % against Qwen4 in A 38.8 %.
- **Do small models gain more from C?** No: +29 points on average against +49 for the primary models.
- **Causes of the silently wrong answers (not planned):** see `claude/silent-errors_section-4-3.md`. In A, 507 of 632 silently wrong runs (80 %) used another amount column than the one defined for revenue, price, or profit; in B, C, and D none did. In C, 25 of 44 gave the asked values correctly, but with additional rows.
- **Special cases (not planned; confirmed on 1 January 2027):** 16 runs were wrong only on the perturbed copy, because it spreads receipts over several stores (fault of the copy). 4 runs listed a day without sales with revenue 0 (debatable). Counted as correct, they change no verdict.
- **Fault in the date table:** 1 April, 1 July, and 1 October 2002 are stored in the previous quarter. All 24 runs that used the stored quarter were wrong, all with self-written SQL. MetricFlow calculates the quarter from the date, so C is not affected.

## 5 Figures

`analysis/figures.py` draws six figures from the tables in `results/analysis/`: accuracy, differences, complexity classes, revenue definition (Section 4.2), outcomes (4.3), and questions outside the semantic layer (4.4).

## 6 Checks

| Check | Result |
|---|---|
| Runs | 5,760 of 5,760; 0 with another model identifier; Qwen4 always served by Alibaba |
| Run files against `evaluated.csv` | same 5,760 runs; token counts identical; no failed call left |
| Start and end of the calls (UTC) | 29 December 2026, 18:36, to 30 December 2026, 03:42 |
| Prompts | identical to round 4 of the pilot in all 30 comparable cases; no run taken over from the pilot |
| Stored answers of the providers (`check_cached_answers.py`) | no sign |
| All answers evaluated again on artificial data with the confirmed properties of the real data (faulty quarter, day without sales) | 5,754 of 5,760 with the same outcome; the other 6 (M17, R06) lack a filter that made no difference on the real data |
| Manual audit by the author (before the correction) | 88 of 91 judgements agree (96.7 %, 95 % interval 90.8 to 98.9 %). The three disagreements are the three runs with the logging fault (R08 in D with Opus, T10 in C with Qwen4, R20 in C with Astra); after the correction, 91 of 91 agree |
| Number of tests per family | 12, 8, 6, 4, as planned |
| p-values, Holm correction, differences, and intervals recalculated from the counts with separate code | 108 of 108 tests identical (main, strict, without the pilot questions) |
| Descriptive tables in the three reports | identical |
| Splits added up to the overall accuracy | identical (rounding only) |
| `evaluated.csv` of 1 January evaluated again | all four reports identical |
| Numbers printed in the figures compared with `evaluated.csv` | 223 of 223 identical |
| Cost | USD 26.17 at list prices (projected: 26.46) |

Known wording fault: the report without the pilot questions gives "a second reading" as the reason. The real reason is stated in Section 7.4 of the freeze protocol.
