"""Three charts for the README."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": "#cccccc", "xtick.color": GREY, "ytick.color": GREY,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.savefig(ROOT / "images" / name, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def order_bands():
    d = pd.read_csv(ROOT / "results/05_order_frequency.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    x, w = range(len(d)), 0.36
    for off, col, colour, label in [(-0.19, "customer_pct", ORANGE, "% of customers"), (0.19, "sales_pct", BLUE, "% of known-customer sales")]:
        bars = ax.bar([i + off for i in x], d[col], w, color=colour, label=label)
        ax.bar_label(bars, fmt="%.0f%%", padding=2, color=INK, fontsize=9)
    ax.set_xticks(list(x), d["order_band"])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, loc="upper center")
    ax.set_title("8% of customers bring in half of known-customer sales", loc="left", fontweight="bold", pad=12)
    save(fig, "customers_vs_sales.png")


def cohort_heatmap():
    d = pd.read_csv(ROOT / "results/03_cohort_retention.csv")
    # Dec 2010 is left out: the data starts then, so older customers would look new.
    # Dec 2011 has only 9 days, so its cells are left out too.
    d = d[d["cohort_month"].between("2011-01", "2011-10") & (d["months_later"] > 0)]
    calendar = d["cohort_month"].str[5:].astype(int) + d["months_later"]
    p = d[calendar <= 11].pivot(index="cohort_month", columns="months_later", values="retained_pct")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.imshow(p, cmap=LinearSegmentedColormap.from_list("b", ["#eaf3fd", BLUE]), aspect="auto", vmin=5, vmax=40)
    for i in range(p.shape[0]):
        for j in range(p.shape[1]):
            if pd.notna(p.iat[i, j]):
                ax.text(j, i, f"{p.iat[i, j]:.0f}%", ha="center", va="center", fontsize=9)
    ax.set_xticks(range(p.shape[1]), p.columns)
    ax.set_yticks(range(p.shape[0]), p.index)
    ax.set_xlabel("Months after first order", color=GREY)
    ax.set_ylabel("Month of first order", color=GREY)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Share of new customers who order again, by month", loc="left", fontweight="bold", pad=12)
    save(fig, "cohort_retention.png")


def model_check():
    d = pd.read_csv(ROOT / "results/model_comparison.csv").iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 2.6))
    bars = ax.barh(d["method"], d["pct_of_top_20pct_who_bought"], 0.55, color=BLUE)
    ax.bar_label(bars, fmt="%.1f%%", padding=4, color=INK)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_title("Top 20% of customers picked by each method: how many ordered in 90 days",
                 loc="left", fontweight="bold", pad=12, fontsize=11)
    save(fig, "model_vs_rules.png")


if __name__ == "__main__":
    order_bands(), cohort_heatmap(), model_check()
