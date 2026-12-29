# Case study: which customers should an online shop try to win back first?

**Customer strategy and retention · E-commerce**

> Practice project on a public dataset. Not client work.

## The answer

**Contact the top 100 quiet repeat customers first. They spent £273k in the period and have placed no order in the last 90 days.**

- **A small group carries the shop.** 332 customers, 8% of the total, bring in half of the sales that can be linked to a customer.
- **Most new customers don't come straight back.** About 1 in 5 ordered again the following month.
- **No machine learning needed.** Sorting customers by number of past orders worked as well as a model.

## The business question

An online gift shop has 13 months of orders. Where should it spend its effort on keeping customers? I broke that into four questions:

1. Which customers does the shop depend on?
2. Do new customers come back?
3. Who has gone quiet, and what were they worth?
4. What is the simplest way to choose who to contact?

## What I found

![Dashboard](images/dashboard.png)

**Interactive dashboard:** download [`dashboard.html`](dashboard.html) and open it in a browser. Click any bar to filter.

### 1. The shop depends on 332 people

They placed 11 or more orders each and make up half of linked sales (43% of all sales). About a third of customers (35%) ordered only once and bring in 6.5% of linked sales.

![Share of customers and sales by number of orders](images/customers_vs_sales.png)

### 2. The second order is the weak point

About 1 in 5 customers who first bought between January and October 2011 ordered again the following month.

![Monthly retention by first-order month](images/cohort_retention.png)

### 3. There is a clear win-back list

595 repeat customers had placed no order in the last 90 days. They spent £572k in the period. The top 100 account for £273k of that, and they are listed in the [Excel report](excel/Customer_Retention_Report.xlsx).

### 4. A simple rule is enough

I tested who would order in the next 90 days. Among each method's top 20% of customers, 89.9% of the model's picks ordered. Sorting by number of past orders got 89.6%.

![Model compared with two simple rules](images/model_vs_rules.png)

## The options

| Option | For | Against |
|---|---|---|
| Contact all 595 quiet repeat customers | Reaches everyone who lapsed | Spreads effort over many small accounts |
| **Start with the top 100 (my pick)** | 100 people hold £273k of the £572k | Leaves out 495 smaller customers at first |
| Chase one-time buyers | A large group, 35% of customers | They bring in only 6.5% of linked sales |

## What I recommend

1. **First:** contact the top 100 quiet repeat customers. Leave a random part of the list out and compare, so you know if it worked.
2. **Alongside:** look after the 332 most frequent buyers by name. Losing a few would hurt.
3. **Next:** aim a second-order offer at first-time buyers in their first month.
4. **Fix the data:** record a customer ID on every order. 15% of net sales can't be linked to anyone.

## Risks

| Risk | What it could change | How to check |
|---|---|---|
| The list shows past spend, not how much would come back | The win-back value could be far lower | Compare with the group left out |
| "Lapsed" means 90 days without an order, which is a choice. Half of repeat orders come within 28 days and 75% within 58 | The list gets longer or shorter | Change the number of days in the Excel report |
| One shop and about one year, so seasonality can't be separated from growth. December 2011 covers only nine days | Quiet customers may be seasonal | Add another year of data |
| The data starts in December 2010, so "first order" may not be a customer's real first order | The repeat rate could be off | Use older order history |

## How I did it

541,909 raw rows became 531,843. Every step is counted in [`results/cleaning_log.csv`](results/cleaning_log.csv).

- 5,268 exact duplicate rows removed
- 2,300 lines that aren't products removed: postage, Amazon fees, bad debt, vouchers
- 2,498 zero-price lines removed
- Cancellations, discounts and manual corrections kept, so sales are net. They never count as orders

**Correction, December 2026:** an earlier version removed the manual corrections too. One of them cancelled a £38,970 order three minutes after it was placed, so that customer wrongly topped the win-back list. The list was worth £572k, not £609k.

The duplicates could include a few genuine repeated lines.

## Files

| Path | What it is |
|---|---|
| [`excel/Customer_Retention_Report.xlsx`](excel/Customer_Retention_Report.xlsx) | Report with live formulas. Change the "lapsed" days and the segments recalculate |
| [`sql/`](sql) | Six queries: monthly KPIs, new vs returning, cohorts, concentration, frequency, cancellations |
| [`src/`](src) | Cleaning, model test, charts and exports |
| [`results/`](results) | Output of every query, plus a log of rows removed in cleaning |
| [`powerbi/`](powerbi) | Star schema tables and DAX measures |

**Tools:** Python (pandas, scikit-learn), SQL (SQLite), Excel, Power BI-ready data model

## Run it

```bash
pip install -r requirements.txt
python run_all.py
pytest
```

## Data

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. Licensed CC BY 4.0. Downloaded from a [public copy](https://github.com/databricks/Spark-The-Definitive-Guide/tree/master/data/retail-data) and cleaned as described above.

**Related projects:** [Sales file checker](https://github.com/Chaitanya040702/sales-file-checker) finds errors in a sales file before anyone reports on it. [Customer message sorter](https://github.com/Chaitanya040702/customer-message-sorter) sorts support messages and passes the unsure ones to a person.
