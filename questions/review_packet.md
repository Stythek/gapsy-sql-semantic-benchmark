<!-- Ambiguity review (Step 8). This file goes to the two people together with their form, and it is the
prompt of the model readers (scripts/ambiguity_review.py). Before sending it: align Part 2 with
docs/requirements.md (plain words, no column names) and delete this comment. -->

# Reading the questions of a sales analysis

## Part 1: What you do

You get a list of questions that a sales controller might ask about the store sales of a retail chain. For each question, write down in plain words **how you understand it**.

- **Do not answer the questions.** You do not need the data, a calculation, or SQL. No technical knowledge is required; it is enough to know what revenue or a receipt is.
- For each question, fill in the columns of the form:

| Column | What to write | Example |
|---|---|---|
| measured | what is counted or summed | revenue; number of receipts |
| which_sales | which sales count (a filter), or "all" | only the category Books; only sales with a TV promotion |
| broken_down_by | how the answer is split up, or "-" | per store state; per month |
| period | which time span | calendar year 2001; 1 to 17 July 2001 |
| expected_answer | what the answer looks like | one number; a list with one row per state; a ranking of five brands |
| other_reading | another way to understand the question, or "none" | "the most" can mean most pieces or highest revenue |
| natural_wording | would a business user ask it like this? "yes", or a more natural wording | yes |

- **"Unclear" or "could also mean …" is the most useful answer you can give.** We are looking for questions that can be understood in more than one way. There are no wrong answers.
- Use Part 2 for the meaning of business terms. If a term is defined there, use that meaning.
- The first two rows of the form are filled-in examples.
- Work alone and do not discuss the questions with anyone. If something is unclear, write it into the form instead of asking.
- Plan about one to two minutes per question.

## Part 2: The data and the business terms

**The data.** Sales in the stores of a US retail chain from 1998 to 2002. Each sale belongs to a receipt, a product, a store, and a date, and, where known, to a customer and a promotion. Online and catalogue sales are not included. Amounts are in US dollars.

**Business terms**

| Term | Meaning |
|---|---|
| revenue | amount customers paid after price reductions and coupons, before tax |
| net profit | revenue minus the purchase cost of the goods |
| units sold | number of pieces sold |
| transactions (sales receipts) | number of sales receipts |
| buying customers | number of different customers who bought something |
| gross sales | sales amount after price reductions, before coupons |
| coupon amount | value of the coupons redeemed |
| average ticket value | revenue per transaction |
| average revenue per buying customer | revenue per buying customer |
| average units per transaction | units sold per transaction |
| average selling price | gross sales per unit sold |
| profit margin | net profit as a share of revenue |
| revenue growth compared with the previous year | relative change in revenue compared with the same period one year earlier |
| year-to-date revenue | revenue from 1 January up to the given date |

**Attributes**

| Attribute | Meaning |
|---|---|
| item category | top-level product group, for example Books, Sports, Women |
| item class | subdivision of a category |
| brand | brand name of the product |
| manufacturer | company that made the product |
| store name, store county, store state | the store and where it is located |
| customer's country of birth | country in which the customer was born |
| preferred customer | whether the customer has preferred-customer status (yes or no) |
| TV promotion, e-mail promotion | whether the sale belonged to a promotion advertised on TV or sent by e-mail |
| date | day, month, quarter, calendar year |
