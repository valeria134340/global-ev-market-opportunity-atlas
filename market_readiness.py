"""Rebuild the 2024 six-market readiness comparison from the open IEA extract."""
import pandas as pd

from atlas import DATA, ROOT, run_sql, validate
from presentation import EDGE, MINT, PURPLE, plt, save, setup


METRICS = ["sales_yoy_pct", "sales_share_pct", "public_points_per_1000_ev_cars"]
WEIGHTS = pd.DataFrame(
    {"growth_priority": [0.60, 0.20, 0.20], "charging_priority": [0.20, 0.20, 0.60]},
    index=METRICS,
)


def scorecard(summary):
    metrics = summary.set_index("country").rename(
        columns={"density_end": "public_points_per_1000_ev_cars"}
    )[METRICS]
    minimum = metrics.min()
    spread = metrics.max() - minimum
    if spread.le(0).any():
        raise ValueError("Each readiness indicator must vary across the six markets.")
    normalized = (metrics - minimum) / spread
    scores = 100 * normalized.dot(WEIGHTS)
    # Rank at the same precision exported in the CSV to make ties reproducible.
    ranks = scores.round(6).rank(ascending=False, method="min").astype(int)
    return metrics.join(scores.add_suffix("_score")).join(ranks.add_suffix("_rank"))


def chart_ranks(results, destination):
    chart = (
        "market-readiness",
        "Market rankings under two priorities",
        "Six markets, 2024  /  60% weight on either sales growth or public charging density",
    )
    fig, ax = setup(chart, legend=True)
    fig.subplots_adjust(left=0.23, right=0.92, bottom=0.18)
    ranked = results.sort_values("growth_priority_rank", kind="stable")
    positions = range(len(ranked))
    growth = ranked["growth_priority_rank"].to_numpy()
    charging = ranked["charging_priority_rank"].to_numpy()

    for y, first, second in zip(positions, growth, charging):
        ax.plot([first, second], [y - 0.13, y + 0.13], color=EDGE, linewidth=1, alpha=0.65)
    ax.scatter(growth, [y - 0.13 for y in positions], label="Growth priority",
               marker="o", s=95, color=PURPLE, edgecolor=EDGE, linewidth=1, zorder=3)
    ax.scatter(charging, [y + 0.13 for y in positions], label="Charging priority",
               marker="D", s=72, color=MINT, edgecolor=EDGE, linewidth=1, zorder=3)
    ax.set_yticks(positions, ranked.index)
    ax.set_ylim(len(ranked) - 0.55, -0.45)
    ax.set_xticks(range(1, len(ranked) + 1))
    ax.set_xlim(0.60, len(ranked) + 0.35)
    ax.set_xlabel("Rank within the six markets  /  1 is highest")
    ax.grid(axis="x")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.02), frameon=False, ncols=2)
    save(fig, destination, chart)


def main():
    _, summary, _ = run_sql(validate(pd.read_csv(DATA)))
    results = scorecard(summary)
    destination = ROOT / "report"
    results.to_csv(destination / "market-readiness.csv", float_format="%.6f")
    chart_ranks(results, destination)
    print(results.round(3).to_string())


if __name__ == "__main__":
    main()
