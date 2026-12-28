# Who comes back? Customer retention for an online shop

An online gift shop has 13 months of order data. Which customers does it depend on, who has gone quiet, and who should it contact first?

**Built with:** Python (pandas, scikit-learn) · SQL (SQLite) · Excel · Power BI-ready data model

> Practice project on a public dataset. Not client work.

**Related projects:** [Sales file checker](https://github.com/Chaitanya040702/sales-file-checker) finds errors in a sales file before anyone reports on it. [Customer message sorter](https://github.com/Chaitanya040702/customer-message-sorter) sorts support messages and passes the unsure ones to a person.

![Dashboard](images/dashboard.png)

**Interactive dashboard:** download [`dashboard.html`](dashboard.html) and open it in a browser. Click any bar to filter.

## What the data says

**1. A small group carries the shop.** The 332 customers with 11 or more orders are 8% of customers and half of the sales that can be linked to a customer (43% of all sales). About a third of customers (35%) ordered only once and bring in 6.5% of linked sales.

![Share of customers and sales by number of orders](images/customers_vs_sales.png)

**2. Most new customers don't come straight back.** About 1 in 5 customers who first bought between January and October 2011 ordered again the following month.

![Monthly retention by first-order month](images/cohort_retention.png)

**3. There is a clear win-back list.** 595 repeat customers had placed no order in the last 90 days. They spent £572k in the period. The top 100 account for £273k of that, and they are listed in the Excel report.

**4. A simple rule was as good as the model.** I tested whether machine learning could pick who would order in the next 90 days. Among each method's top 20% of customers, 89.9% of the model's picks ordered. Simply sorting by number of past orders got 89.6%. For this shop I would use the simple sort.

![Model compared with two simple rules](images/model_vs_rules.png)

## What I would do

- Contact the top 100 quiet repeat customers first. Measure it by leaving a random part of the list out and comparing.
- Look after the 332 most frequent buyers by name. Losing a few would hurt.
- Aim a second-order offer at first-time buyers in their first month.
- Record a customer ID on every order. 15% of net sales can't be linked to anyone.

## What's in here

| Path | What it is |
|---|---|
| [`excel/Customer_Retention_Report.xlsx`](excel/Customer_Retention_Report.xlsx) | Report with live formulas. Change the "lapsed" days and the segments recalculate |
| [`sql/`](sql) | Six queries: monthly KPIs, new vs returning, cohorts, concentration, frequency, cancellations |
| [`src/`](src) | Cleaning, model test, charts and exports |
| [`results/`](results) | Output of every query, plus a log of rows removed in cleaning |
| [`powerbi/`](powerbi) | Star schema tables and DAX measures |

## How the data was cleaned

541,909 raw rows became 531,843. Every step is counted in [`results/cleaning_log.csv`](results/cleaning_log.csv).

- 5,268 exact duplicate rows removed
- 2,300 lines that aren't products removed: postage, Amazon fees, bad debt, vouchers
- 2,498 zero-price lines removed
- Cancellations, discounts and manual corrections kept, so sales are net. They never count as orders

**Correction, December 2026:** an earlier version removed the manual corrections too. One of them cancelled a £38,970 order three minutes after it was placed, so that customer wrongly topped the win-back list. The list was worth £572k, not £609k.

## Limits

- One shop and about one year, so seasonality can't be separated from growth.
- December 2011 covers only nine days.
- The data starts in December 2010, so "first order" may not be a customer's real first order.
- "Lapsed" means 90 days without an order. That is a choice: half of repeat orders come within 28 days and 75% within 58.
- The duplicates could include a few genuine repeated lines.
- The win-back list shows past spend. It doesn't predict how much would come back.

## Run it

```bash
pip install -r requirements.txt
python run_all.py
pytest
```

## Data

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. Licensed CC BY 4.0. Downloaded from a [public copy](https://github.com/databricks/Spark-The-Definitive-Guide/tree/master/data/retail-data) and cleaned as described above.
