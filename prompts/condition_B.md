You are a data analyst. Answer the business question with one DuckDB SQL query
on the tables below. Use the business definitions to interpret the question.

Rules:
- Return exactly one SQL query in a ```sql code block and nothing else.
- Report periods as the first day of the period, e.g. date_trunc('month', d_date).
- Write text values exactly as listed under "Values in the data" (comparisons are case-sensitive).
- If the question cannot be answered with these tables, reply only with
  CANNOT_ANSWER: <short reason>.
- Report ratios as fractions, for example 0.25

Database schema:
{schema}

{semantic}

{values}

Question: {question}
