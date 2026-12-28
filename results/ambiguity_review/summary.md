# Ambiguity review: summary

Questions: 90; model readers: mistral_large, deepseek_pro; forms for people: 11 sent, 4 returned (not returned: human_1, human_2, human_3, human_6, human_9, human_10, human_11); stratified random samples, seed 20261219.

## Readers

| Reader | Questions read | Flags | Controls noticed |
|---|---:|---:|---:|
| human_4 | 20 | 2 | 2 of 2 |
| human_5 | 1 | 0 | 1 of 1 |
| human_7 | 20 | 4 | 2 of 2 |
| human_8 | 10 | 1 | 0 of 0 |
| mistral_large | 90 | 9 | 2 of 2 |
| deepseek_pro | 90 | 4 | 2 of 2 |

## Decisions

Questions with a genuine second reading (rewritten): 4 of 90

Per class: ratio_derived 1, single_fact 2, time_comparison 1

Patterns: total or average (3), scope of an average (1)

Questions reworded without a second reading (clarity, naturalness): 3

Earlier rounds (previous wordings):

- decisions_round1: 19 of 90 questions had a genuine second reading and were rewritten; 6 more were reworded without one

## Share of ambiguous questions among the questions read by a person

3 of 46 different questions had a genuine second reading (6.5 %, 95 % Wilson interval 2.2 to 17.5 %).

## Agreement between people (questions read by more than one person)

| Questions | all flag | none flags | they differ | same result |
|---:|---:|---:|---:|---:|
| 5 | 1 | 4 | 0 | 100 % |

## People and model readers on the questions read by a person

A question counts as flagged by a person if at least one person's reading was flagged.

| Model reader | both flag | only person | only model | neither | ambiguous questions found by the model |
|---|---:|---:|---:|---:|---:|
| mistral_large | 4 | 2 | 3 | 37 | 3 of 3 |
| deepseek_pro | 3 | 3 | 0 | 40 | 1 of 3 |
| any model | 4 | 2 | 3 | 37 | 3 of 3 |
