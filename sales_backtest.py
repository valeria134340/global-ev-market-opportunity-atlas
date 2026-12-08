"""Compare one-year EV sales estimates using openly licensed IEA history."""
import pandas as pd

from atlas import DATA, ROOT, validate
from presentation import EDGE, MINT, MUTED, PURPLE, TEXT, plt


CHART_EXTRACT = ROOT / "data" / "iea_2026_chart_china_us_sales.csv"
MARKETS_2025 = ("China", "United States")


def load_chart_sales():
    chart = pd.read_csv(CHART_EXTRACT)
    observed = set(chart[["country", "year"]].itertuples(index=False, name=None))
    expected = {(country, year) for country in MARKETS_2025 for year in range(2022, 2026)}
    if observed != expected or len(chart) != len(expected):
        raise ValueError("Expected one public-chart record per country and year, 2022–2025.")
    if not chart.sales_million.gt(0).all() or chart.sales_million.isin([float("inf")]).any():
        raise ValueError("Chart sales must be finite and positive.")
    chart["ev_sales"] = (chart.sales_million * 1_000_000).round().astype(int)
    return chart.pivot(index="country", columns="year", values="ev_sales")


def estimate(history, actual, year, evaluation):
    prior = history.loc[actual.index, year - 1]
    earliest = history.loc[actual.index, year - 3]
    trend = prior + (prior - earliest) / 2
    return pd.DataFrame({
        "evaluation": evaluation,
        "year": year,
        "actual_sales": actual,
        "carry_forward_estimate": prior,
        "recent_trend_estimate": trend,
        "carry_forward_error": prior - actual,
        "recent_trend_error": trend - actual,
    }).reset_index()


def plot_2025(result, destination):
    rows = result.set_index("country").loc[list(MARKETS_2025)]
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    fig.subplots_adjust(left=0.20, right=0.93, top=0.71, bottom=0.23)
    fig.text(0.06, 0.92, "Two ways to estimate 2025 EV sales", fontsize=21, fontweight="bold")
    fig.text(0.06, 0.86, "One-year estimates using 2022–2024 history, compared with published 2025 sales",
             fontsize=10.5, color=MUTED)
    for field, offset, color, label in (
        ("carry_forward_error", -0.17, PURPLE, "Carry forward"),
        ("recent_trend_error", 0.17, MINT, "Recent trend"),
    ):
        bars = ax.barh([i + offset for i in range(len(rows))], rows[field] / 1e6,
                       height=0.27, color=color, edgecolor=EDGE, label=label)
        ax.bar_label(bars, fmt="%+.2f", padding=5, color=TEXT)
    ax.set_yticks(range(len(rows)), rows.index)
    ax.invert_yaxis()
    ax.set_xlim(-2.35, 1.25)
    ax.set_axisbelow(True)
    ax.grid(axis="x")
    ax.axvline(0, linewidth=0.8, color=EDGE)
    ax.tick_params(length=0, pad=6)
    ax.set_xlabel("Estimate minus published sales (million cars)")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), frameon=False, ncols=2)
    fig.text(0.06, 0.080, "Reference sales are published to 0.1 million. Error labels are approximate.",
             fontsize=8.5, color=MUTED)
    fig.text(0.06, 0.045,
             "Sources: IEA Global EV Outlook 2025 and Global electric car sales, 2020–2026 (CC BY 4.0).",
             fontsize=8.5, color=MUTED)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main():
    history = validate(pd.read_csv(DATA)).pivot(index="country", columns="year", values="ev_sales")
    chart = load_chart_sales()
    holdouts = [
        estimate(history.loc[:, :year - 1], history[year], year, "historical_holdout")
        for year in (2023, 2024)
    ]
    published_check = estimate(history.loc[:, :2024], chart[2025], 2025, "public_chart_check")
    chart_only_check = estimate(chart.loc[:, :2024], chart[2025], 2025, "chart_inputs_sensitivity")
    result = pd.concat([*holdouts, published_check, chart_only_check], ignore_index=True)
    destination = ROOT / "report"
    result.to_csv(destination / "sales-backtest.csv", index=False, float_format="%.1f")
    plot_2025(published_check, destination / "sales-backtest.png")
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
