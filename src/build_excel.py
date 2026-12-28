"""Build the Excel report. Totals are live formulas, so changing the yellow cell updates them."""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
FONT, HEAD = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True, color="FFFFFF")
BOLD, TITLE = Font(name="Arial", size=10, bold=True), Font(name="Arial", size=14, bold=True)
NOTE = Font(name="Arial", size=9, italic=True, color="666666")
FILL, YELLOW = PatternFill("solid", fgColor="1F3A5F"), PatternFill("solid", fgColor="FFFF00")


def header(ws, row, names):
    for col, name in enumerate(names, 1):
        c = ws.cell(row, col, name)
        c.font, c.fill, c.alignment = HEAD, FILL, Alignment(wrap_text=True, vertical="center")


def widths(ws, sizes):
    for i, w in enumerate(sizes, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def main():
    cust = pd.read_csv(ROOT / "results/customers.csv", parse_dates=["last_order"])
    monthly = pd.read_csv(ROOT / "results/01_monthly_kpis.csv")
    wb = Workbook()
    ws, wm, wl, wc = wb.active, wb.create_sheet("Monthly"), wb.create_sheet("Win-back list"), wb.create_sheet("Customers")
    ws.title = "Summary"

    # Customers: segment is a formula driven by the lapse setting on Summary
    header(wc, 1, ["Customer ID", "Country", "Last order", "Days since order", "Orders",
                   "Net sales (£)", "Avg order (£)", "Segment"])
    for r, x in enumerate(cust.itertuples(), 2):
        seg = (f'=IF(E{r}>=2,IF(D{r}<=Summary!$B$4,"Active repeat","Lapsed repeat"),'
               f'IF(D{r}<=Summary!$B$4,"Recent one-time","Lapsed one-time"))')
        for c, v in enumerate([x.customer_id, x.country, x.last_order.to_pydatetime(), x.recency_days,
                               x.orders, x.net_sales, x.avg_order_value, seg], 1):
            cell = wc.cell(r, c, v)
            cell.font = FONT
            cell.number_format = {3: "dd-mmm-yyyy", 6: "#,##0", 7: "#,##0"}.get(c, "General")
    last = len(cust) + 1
    wc.freeze_panes, wc.auto_filter.ref = "A2", f"A1:H{last}"
    widths(wc, [12, 18, 13, 12, 9, 13, 12, 18])

    ws["A1"], ws["A1"].font = "Customer retention report: UK online gift shop", TITLE
    ws["A2"], ws["A2"].font = "Public dataset (UCI Online Retail, Dec 2010 to 9 Dec 2011). Practice project, not client work.", NOTE
    ws["A4"], ws["B4"], ws["C4"] = "Days without an order = lapsed", 90, "Change the yellow cell and the table recalculates"
    ws["A4"].font, ws["B4"].font, ws["C4"].font = BOLD, Font(name="Arial", size=10, color="0000FF"), NOTE
    ws["B4"].fill = YELLOW
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="365")
    ws.add_data_validation(dv)
    dv.add("B4")
    header(ws, 6, ["Segment", "Customers", "% of customers", "Net sales (£)", "% of net sales", "Avg net sales (£)"])
    for r, s in enumerate(["Active repeat", "Lapsed repeat", "Recent one-time", "Lapsed one-time"], 7):
        row = [s, f"=COUNTIF(Customers!$H$2:$H${last},A{r})", f"=B{r}/B$11",
               f"=SUMIFS(Customers!$F$2:$F${last},Customers!$H$2:$H${last},A{r})", f"=D{r}/D$11",
               f"=IF(B{r}=0,0,D{r}/B{r})"]
        for c, v in enumerate(row, 1):
            ws.cell(r, c, v).font = FONT
    for c, v in enumerate(["Total", "=SUM(B7:B10)", "=SUM(C7:C10)", "=SUM(D7:D10)", "=SUM(E7:E10)", "=D11/B11"], 1):
        ws.cell(11, c, v).font = BOLD
    for r in range(7, 12):
        for c, f in {2: "#,##0", 3: "0.0%", 4: "#,##0", 5: "0.0%", 6: "#,##0"}.items():
            ws.cell(r, c).number_format = f
    ws["A13"], ws["A13"].font = "Net sales = sales minus cancellations, discounts and manual corrections. Postage and fees are left out. Orders without a customer ID are not in this sheet.", NOTE
    widths(ws, [32, 13, 15, 15, 15, 17])

    header(wm, 1, ["Month", "Net sales (£)", "Orders", "Known customers", "Avg order (£)"])
    for r, x in enumerate(monthly.itertuples(index=False), 2):
        for c, v in enumerate(x, 1):
            cell = wm.cell(r, c, v)
            cell.font, cell.number_format = FONT, "#,##0"
    end = len(monthly) + 1
    wm.cell(end + 2, 1, "2011-12 covers 1 to 9 December only.").font = NOTE
    widths(wm, [11, 14, 10, 17, 14])
    ch = BarChart()
    ch.title, ch.legend, ch.roundedCorners, ch.width, ch.height = "Net sales by month (£)", None, False, 20, 9
    ch.add_data(Reference(wm, min_col=2, min_row=1, max_row=end), titles_from_data=True)
    ch.set_categories(Reference(wm, min_col=1, min_row=2, max_row=end))
    ch.series[0].graphicalProperties.solidFill = "257DE0"
    ch.title.overlay, ch.x_axis.delete, ch.y_axis.delete, ch.gapWidth = False, False, False, 60
    wm.add_chart(ch, "G2")

    # Repeat buyers who have gone quiet, biggest first
    top = cust[cust["segment"] == "Lapsed repeat"].nlargest(100, "net_sales")
    wl["A1"], wl["A1"].font = "Top 100 repeat customers with no order in the last 90 days", TITLE
    wl["A2"], wl["A2"].font = "Fixed list at 90 days, sorted by past net sales. For another cut-off, filter the Customers sheet.", NOTE
    header(wl, 4, ["Customer ID", "Country", "Last order", "Days since order", "Orders", "Net sales (£)",
                   "Contacted? (fill in)", "Outcome (fill in)"])
    for r, x in enumerate(top.itertuples(), 5):
        for c, v in enumerate([x.customer_id, x.country, x.last_order.to_pydatetime(), x.recency_days, x.orders,
                               x.net_sales], 1):
            cell = wl.cell(r, c, v)
            cell.font, cell.number_format = FONT, {3: "dd-mmm-yyyy", 6: "#,##0"}.get(c, "General")
    wl.freeze_panes = "A5"
    widths(wl, [12, 18, 13, 12, 9, 13, 15, 24])
    wb.save(ROOT / "excel/Customer_Retention_Report.xlsx")


if __name__ == "__main__":
    main()
