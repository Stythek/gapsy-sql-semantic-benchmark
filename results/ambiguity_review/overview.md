# Questions for which a reader named another reading

Written by `ambiguity_review.py merge`. Another reading is a hint, not a decision: check whether the words of the question really allow it.

46 of 95 rows (controls included).

**R02 / S08:** How many different customers with preferred-customer status bought something in 2002, and for how much revenue?

- mistral_large: the revenue could be read as the total revenue of all sales in 2002, not just from the preferred customers

**R06 / U02:** How much did customers pay before taxes in the online shop in 2002?

- mistral_large: Part 2 states that online and catalogue sales are not included in the data, so this may be unanswerable; 'online shop' could be a mistake for store sales
- deepseek_pro: The data explicitly excludes online sales. If taken literally, the answer would be zero, but this may be a misunderstanding.

**R09 / R02:** What was the average ticket value per store name in 2002?

- mistral_large: could be misread as average revenue per store (total revenue divided by number of stores) instead of average revenue per transaction within each store

**R10 / T12:** What was the revenue on each day of March 2002?

- mistral_large: could mean only days with at least one sale, or all 31 calendar days including days with zero revenue

**R11 / S10:** How high was the amount customers paid before tax in December 2001?

- mistral_large: could also mean gross sales (before coupons) if 'amount paid' is read as the price before coupon redemption

**R17 / M02:** Which category had the highest net profit in 2000 in all stores named bar together, and how high was it?

- mistral_large: could also mean stores whose name contains 'bar' rather than exactly 'bar'

**R23 / M05:** Which nine birth countries had the most buying customers in 2002, and what were the number of buying customers and the total revenue of each country?

- deepseek_pro: "most buying customers" could mean most different customers or most transactions by customers from that country

**R27 / G02:** How much revenue did stores with more than 275 employees make in 2002?

- mistral_large: unclear whether the number of employees per store is available in the data, as it is not listed among the attributes; also 'more than 275' strictly means over 275, not 275 or more

**R28 / G03:** How much revenue was made on public holidays in 2001?

- mistral_large: unclear which public holidays count (for example US federal, state, or all holidays), since the data provides only the date without a holiday flag
- deepseek_pro: unclear which days count as public holidays; could also mean revenue per individual holiday

**R33 / T13:** How did revenue change from 2001 to 2002 per store name and category, as a relative change?

- mistral_large: "per store name and category" could be read as two separate breakdowns (one by store, one by category) rather than by the combination of both

**R35 / C2:** How did the Books category do in 2002 compared with before?

- human_4: "do" can be relative or absolute numbers, "before" might be 2001? but unclear
- mistral_large: "how did it do" could refer to revenue, units, profit, or margin; "before" could mean 2001, all previous years combined, or their average; the answer could be overall or broken down by store, month, etc.
- deepseek_pro: "do" could mean revenue, net profit, units sold, or another metric; "before" could mean the year 2001 or all years before 2002

**R35#2 / C2:** How did the Books category do in 2002 compared with before?

- human_5: „compared with before“ can mean the year before that or a time span of multiple years

**R35#3 / C2:** How did the Books category do in 2002 compared with before?

- human_7: It is unclear which time period this refers to and what it pertains to (revenue, net profit, etc.)

**R38 / G04:** Which five item colours sold the most pieces in 2000, and how many?

- mistral_large: "item colour" is not defined in the provided attributes; could refer to an unlisted product attribute, or could be a mistake for "item category", "item class", or "brand"
- deepseek_pro: "item colours" could be an attribute that exists in the data but is not listed in the provided attributes, so the term may be ambiguous or unavailable

**R41 / T03:** How much did the amount customers paid before tax change from 2001 to 2002, as a relative change?

- mistral_large: "amount paid" could be misread as gross sales (before coupons), but Part 2 defines revenue as the amount customers paid after coupons

**R42 / U05:** What revenue do the stores expect for the next three years?

- human_4: unclear: one total, per year, or per store and year
- mistral_large: could be asking for a budget/target rather than a data-based forecast; or could be interpreted as actual revenue for 2003–2005, which is not present in the data (data ends in 2002)
- deepseek_pro: unclear whether this is a forecast based on historical data or an external target

**R44 / U01:** How much revenue was lost through returns in 2001?

- mistral_large: the data description does not mention returns; returns might not be recorded, or might be recorded as negative sales; could be asking for the count of returns instead of the revenue amount
- deepseek_pro: unclear whether "lost" means gross lost revenue or net lost profit after recovering goods

**R46 / M09:** What was the number of receipts per store name and quarter in 2001?

- deepseek_pro: "receipts" might be confused with revenue or units

**R48 / S13:** How many different customers born in Germany bought something in 2001, and for how much revenue?

- human_4: "how much revenue", I assume total, but it could be also average
- human_8: unclear: total revenue or revenue for each customer?
- mistral_large: could be interpreted as average revenue per customer, but the wording "for how much revenue" suggests total revenue
- deepseek_pro: "different customers" could mean distinct customer IDs; revenue could be before or after returns

**R49 / U04:** What was the average customer satisfaction per store in 2002?

- mistral_large: customer satisfaction is not listed among the data attributes or defined in Part 2; could be confused with another metric such as number of complaints or returns
- deepseek_pro: customer satisfaction is not in the defined data; unclear how it is measured or whether it is available

**R51 / M17:** Which ten brands in the Home category had the highest revenue in 2000, and how much?

- mistral_large: "how much" could mean the revenue of each brand or the combined total of the ten brands

**R52 / M08:** Which three categories had the lowest net profit in 2002, and what was it for each? Lowest first.

- mistral_large: "lowest net profit" could be confused with lowest profit margin (relative) instead of absolute net profit
- deepseek_pro: lowest could refer to the smallest negative value if there are losses, or the smallest positive value

**R56 / C1:** What were the sales per store in 2001?

- human_4: "sales" can mean revenue or number of pieces sold
- mistral_large: "sales" is not defined in Part 2; it could mean revenue, gross sales, units sold, or number of transactions
- deepseek_pro: "sales" can mean revenue, gross sales, or units sold

**R56#2 / C1:** What were the sales per store in 2001?

- human_7: Depending on the context, “sales” can also refer to the number of products sold rather than the amount of revenue generated.

**R59 / T17:** Which category had the largest relative revenue growth from 2000 to 2001, and how large was it?

- mistral_large: "how large was it" could be misread as the absolute revenue difference instead of the relative change
- deepseek_pro: largest relative growth could ignore categories with a low base revenue, but the question is still about relative change

**R60 / G01:** What was the amount customers paid before tax in 2001, per city in which the stores are located?

- mistral_large: "amount customers paid before tax" matches revenue (after coupons), but could be confused with gross sales (before coupons) if the coupon part is overlooked

**R61 / R11:** What was the average amount paid per buying customer, before tax, per store name and year in 2001 and 2002?

- mistral_large: "per buying customer" could be misread as per transaction (average ticket value)

**R62 / R15:** What was the profit margin for sales to preferred and to non-preferred customers in 2001?

- mistral_large: unclear whether customers with unknown preferred status are excluded or treated as non-preferred

**R64 / R09:** Counting only receipts with at least one item of the Music category: which three store names had the highest average revenue per receipt from these items in 2001, and how high was it for each?

- human_7: unclear: "from these items"
- mistral_large: "from these items" could mean revenue from only the Music items in the receipt, or the total revenue of the whole receipt that contains Music
- deepseek_pro: the average could be over revenue from all items on such receipts, not just the Music items

**R65 / S16:** How much did customers pay before tax for items of the brand corpmaxi #2 in 2001?

- mistral_large: "amount paid" could be interpreted as gross sales (before coupons) rather than revenue (after coupons)

**R68 / R18:** What was the average amount paid per buying customer born in Germany, before tax, in 2002?

- mistral_large: "per buying customer" could be misread as per transaction (average ticket value) instead of per distinct customer

**R70 / M16:** Which store name had the highest number of different buying customers in June 2001, and how many?

- mistral_large: could be misread as number of transactions (receipts) instead of distinct buying customers

**R71 / T10:** What was the cumulative revenue of 2002 up to the end of June?

- mistral_large: "cumulative" could mean a running total shown for each month up to June, rather than a single sum for Jan–Jun

**R73 / U03:** How many units of each category were in stock at the end of 2001?

- mistral_large: "units in stock" could mean pieces on hand, or distinct products (SKUs) in the assortment; also, the dataset described covers sales, so it is unclear if stock levels are available
- deepseek_pro: could mean units sold during 2001, not stock; data may not contain stock levels

**R75 / S15:** How many transactions belonged to preferred customers in 2000, and how much net profit did they bring?

- mistral_large: "how much net profit" could be read as total net profit or average net profit per transaction

**R77 / R04:** How high was the average revenue per buying customer in 2001, per birth country, for the nine countries with the most buying customers in 2001?

- mistral_large: "average revenue per buying customer" could be confused with "average ticket value" (revenue per transaction); the top-nine ranking could be based on all years rather than only 2001

**R81 / T08:** What was the relative change in revenue in the Books category from 2000 to 2001?

- mistral_large: the percentage could be calculated with 2000 or 2001 as the base

**R82 / M07:** Which item category had the fewest sales receipts in 2001 on which an item of that category was sold with a direct-mail promotion, and how many were there?

- mistral_large: could mean counting the promoted pieces instead of distinct receipts; or a receipt with promoted items from several categories could be counted for each category or assigned to only one
- deepseek_pro: Could also mean the category where the fewest receipts occurred when filtered to direct-mail promoted items, rather than counting receipts containing such items. If a receipt has multiple items, the item category assignment could be ambiguous.

**R83 / M03:** Which five brands sold the most pieces in 2000, and how many? Highest first.

- mistral_large: could be read as manufacturers instead of brands

**R84 / R20:** What was the profit margin of each brand in the Music category in 2001?

- mistral_large: could mean the brand's overall profit margin across all categories (for brands that sell in Music) rather than the margin calculated only from Music sales

**R86 / R10:** Counting only sales with a direct-mail promotion in 2001 and the customers who made them: what was the average revenue per buying customer, per store name?

- mistral_large: could mean using all revenue of those customers (including non-promotional sales) rather than only promotional revenue; or a customer who bought at multiple stores could be counted in each store or only once overall
- deepseek_pro: Unclear whether "customers who made them" means customers who made any direct-mail promoted purchase in 2001, or customers attributable to a specific store. If a customer buys at multiple stores, assigning them per store may be ambiguous.

**R88 / R06:** Which three categories had the highest average selling price in 2000, and how high was it for each? Highest first.

- mistral_large: could be read as revenue per unit sold (after coupons) instead of gross sales per unit

**R89 / R08:** Which category had the highest profit margin in 2001, and what was it?

- mistral_large: could be read as the highest absolute net profit instead of the highest margin ratio

**R90 / R17:** What was the average revenue per buying customer for each combination of store name and category in 2000, counting only the customers who bought in that combination?

- mistral_large: a customer who bought in multiple combinations could be counted in each of them, or assigned to only one combination (e.g., the one where they spent the most)
- deepseek_pro: Unclear whether a customer who buys multiple categories or at multiple stores should be counted once per combination or once overall. It could mean the average revenue per customer for each combination, where a customer is counted only if they purchased in that exact store-category combination.

**R91 / T05:** What was the cumulative revenue of 2001 from January up to and including each month?

- mistral_large: could be misread as cumulative revenue since the start of all data (1998) instead of within 2001

**R92 / R16:** How much was paid per receipt on average, before tax, in each month of 2001?

- mistral_large: "paid" could be interpreted as gross sales per receipt (before coupons) rather than revenue per receipt (after coupons)
