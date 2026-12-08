"""Render the four portfolio charts and a standalone research preview."""
from html import escape
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, MaxNLocator

PAPER, PANEL, TEXT, MUTED, GRID = "#FAF9FC", "#FFFFFF", "#303445", "#565D70", "#E4E1EB"
EDGE = "#656277"
PURPLE, BLUE, PINK, YELLOW, MINT = "#B9A7E6", "#A9D6F5", "#D8B5C3", "#FFE39B", "#72D9C6"
COLORS = (PURPLE, BLUE, PINK, YELLOW, MINT, "#C6C9D7")
LINE_STYLES = ("-", "--", "-.", ":", (0, (6, 2, 1, 2)), (0, (2, 2)))
MARKERS = ("o", "^", "D", "s", "P", "X")
SOURCE = "https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": TEXT,
    "axes.facecolor": PANEL, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.edgecolor": GRID, "grid.color": GRID,
    "savefig.facecolor": PANEL,
})

CHARTS = (
    ("sales-share", "Electric car adoption", "EV share of new passenger-car sales, 2020–2024"),
    ("sales-growth", "How fast did electric car sales change?", "Year-on-year sales growth in 2024"),
    ("charging-density", "Public charging density by market",
     "Public charging points per 1,000 electric passenger cars, 2020–2024"),
    ("charging-growth", "Did public charging keep pace with the fleet?",
     "2024 year-on-year growth in public charging points and electric car stock"),
)


def setup(chart, legend=False):
    stem, title, subtitle = chart
    fig, ax = plt.subplots(figsize=(9.6, 5.45), facecolor=PANEL)
    fig.subplots_adjust(left=0.20 if stem == "sales-growth" else 0.10, right=0.94,
                        top=0.70 if legend else 0.82, bottom=0.16)
    fig.text(0.06, 0.926, title, fontsize=22, fontweight="bold")
    fig.text(0.06, 0.867, subtitle, fontsize=11, color=MUTED)
    credit = "Data: IEA Global EV Outlook 2025 (CC BY 4.0)  /  Adaptation: valeria134340"
    fig.text(0.06, 0.038, credit, fontsize=9, color=MUTED)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def save(fig, destination, chart):
    fig.savefig(destination / f"{chart[0]}.png", dpi=150)
    plt.close(fig)


def trend(frame, field, chart, destination):
    fig, ax = setup(chart, legend=True)
    for (country, data), color, marker, style in zip(
        frame.groupby("country"), COLORS, MARKERS, LINE_STYLES, strict=True
    ):
        ax.plot(data["year"], data[field], color=color, label=country,
                marker=marker, markersize=6, markeredgewidth=0.75, markeredgecolor=EDGE,
                linestyle=style, linewidth=2.1,
                path_effects=[effects.withStroke(linewidth=3.15, foreground=EDGE)])
    ax.set_xticks(range(2020, 2025))
    ax.set_xlim(2019.8, 2024.2)
    ax.set_ylim(bottom=0, top=100 if field == "sales_share_pct" else None)
    if field == "sales_share_pct":
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="y", linewidth=0.7)
    fig.legend(loc="upper left", bbox_to_anchor=(0.06, 0.835), frameon=False, ncol=3)
    save(fig, destination, chart)


def sales_growth(summary, destination):
    fig, ax = setup(CHARTS[1])
    values = summary.set_index("country")["sales_yoy_pct"].sort_values()
    ax.barh(values.index, values, color=[MINT if value >= 0 else PINK for value in values], height=0.62,
            edgecolor=EDGE, linewidth=0.75)
    ax.axvline(0, color=MUTED, linewidth=0.9)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.xaxis.set_major_locator(MaxNLocator(nbins=7))
    ax.grid(axis="x", linewidth=0.7)
    ax.margins(x=0.15)
    for rank, value in enumerate(values):
        ax.annotate(f"{value:+.1f}%", (value, rank), xytext=(6 if value >= 0 else -6, 0),
                    textcoords="offset points", va="center", ha="left" if value >= 0 else "right")
    save(fig, destination, CHARTS[1])


def charging_growth(frame, destination):
    fig, ax = setup(CHARTS[3], legend=True)
    metrics = ["public_points", "ev_stock"]
    previous = frame.loc[frame["year"].eq(2023)].set_index("country")[metrics]
    latest = frame.loc[frame["year"].eq(2024)].set_index("country")[metrics]
    growth = (latest / previous - 1) * 100
    indices = range(len(growth))
    for field, offset, label, color in (
        ("public_points", -0.19, "Public charging points", PURPLE),
        ("ev_stock", 0.19, "Electric car stock", MINT),
    ):
        ax.bar([i + offset for i in indices], growth[field], width=0.35, label=label, color=color, edgecolor=EDGE, linewidth=0.75)
    ax.set_xticks(list(indices), [name.replace("United ", "United\n") for name in growth.index])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="y", linewidth=0.7)
    ax.axhline(0, color=MUTED, linewidth=0.7)
    fig.legend(loc="upper left", bbox_to_anchor=(0.06, 0.815), frameon=False, ncol=2)
    save(fig, destination, CHARTS[3])


STYLE = f"""<style>
:root {{ color-scheme: light; --paper:{PAPER}; --rule:#E3DFEC; --link:#51436F; --panel:{PANEL}; --text:{TEXT}; --muted:{MUTED}; --mint:{MINT};
--purple:{PURPLE}; --blue:{BLUE}; --pink:{PINK}; --yellow:{YELLOW}; }}
* {{ box-sizing:border-box }}
body {{ margin:0; background:var(--paper); color:var(--text); font:17px/1.65 system-ui,sans-serif }}
main {{ max-width:1120px; padding:clamp(22px,4vw,44px) clamp(16px,5vw,56px); margin:auto }}
header {{ border-top:5px solid var(--purple); padding:22px 0 12px }}
.scope {{ display:inline-block; color:var(--text); background:var(--purple); border-radius:6px; padding:3px 10px; font-size:.79rem; font-weight:700; letter-spacing:.025em; margin:0 }}
h1 {{ font-size:clamp(2rem,6vw,3.9rem); line-height:1.08; margin:.2em 0 .4em; max-width:820px }}
h2 {{ font-size:1.55rem; margin:1.6em 0 .4em }}
h3 {{ font-size:1.13rem; margin:1.4em 0 .25em }}
p {{ max-width:76ch; margin:.25em 0 1em }}
a {{ color:var(--link); text-underline-offset:3px }} a:focus-visible {{ outline:2px solid var(--link); outline-offset:3px }} .gallery {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px }}
figure {{ margin:0; padding:8px; border:1px solid var(--rule); background:var(--panel); border-radius:12px; box-shadow:0 3px 12px #3034450a }}
figure a {{ display:block; border-radius:6px }} img {{ width:100%; height:auto; display:block }} figcaption {{ color:var(--muted); padding:4px 8px }}
.table {{ overflow:auto }} table {{ border-collapse:collapse; font-variant-numeric:tabular-nums }}
caption {{ text-align:left; color:var(--text); font-weight:650; padding-bottom:.4em }}
th,td {{ padding:.5em .8em; border-bottom:1px solid var(--rule); text-align:left }} td {{ text-align:right }}
@media(max-width:720px) {{ .gallery {{ grid-template-columns:1fr; gap:12px }} figure {{ padding:4px }} figcaption {{ font-size:.9rem }} th,td {{ padding:.45em .4em; font-size:.82rem }} }}
</style>"""

def render(frame, summary, drilldown, quality, destination: Path):
    trend(frame, "sales_share_pct", CHARTS[0], destination)
    sales_growth(summary, destination)
    trend(frame, "density", CHARTS[2], destination)
    charging_growth(frame, destination)
    by_market = summary.set_index("country")
    sales = by_market.loc[by_market.ev_sales.idxmax()]
    share = by_market.loc[by_market.sales_share_pct.idxmax()]
    growth = by_market.loc[by_market.sales_yoy_pct.idxmax()]
    highest_density = by_market.loc[by_market.density_end.idxmax()]
    cards = "".join(
        f'<figure><a href="{stem}.png" aria-label="Open full-size chart: {escape(title)}">'
        f'<img src="{stem}.png" alt="{escape(subtitle)}"></a>'
        f'<figcaption>{escape(title)}</figcaption></figure>'
        for stem, title, subtitle in CHARTS
    )
    rows = "".join(
        f"<tr><th scope='row'>{row.country} {row.year}</th><td>{row.density:.1f}</td>"
        f"<td>{row.points_yoy_pct:+.1f}%</td><td>{row.stock_yoy_pct:+.1f}%</td>"
        f"<td>{row.density_change:+.1f}</td></tr>"
        for row in drilldown.dropna(subset=["density_change"]).itertuples(index=False)
    )
    comparisons = " ".join(
        f"{'The United States' if name == 'United States' else name} went from {by_market.at[name, 'density_start']:.1f} to "
        f"{by_market.at[name, 'density_end']:.1f} public points per 1,000 cars."
        for name in ("France", "United States")
    )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Global EV Market Opportunity Atlas</title>
{STYLE}</head><body><main>
<header><p class="scope">Open data • Historical observations • 2020–2024</p>
<h1>Global EV Market Opportunity Atlas</h1>
<p>How quickly did electric cars gain share, and did public charging keep pace with the fleet?
A comparison of China, France, Germany, Norway, the United Kingdom and the United States.</p></header>
<section><h2>What the data show</h2>
<p><strong>Market scale, adoption and growth tell different stories.</strong> In 2024,
{sales.name} led this sample in EV sales ({sales.ev_sales / 1e6:.1f} million), while
{share.name} led in share of new-car sales ({share.sales_share_pct:.0f}%).
{growth.name} recorded the strongest annual EV sales growth ({growth.sales_yoy_pct:+.1f}%).</p>
<p><strong>Charging density measures points relative to the fleet.</strong>
{highest_density.name} led the sample in 2024 with {highest_density.density_end:.1f} public points
per 1,000 electric cars. That measure helps screen markets for closer study of charging access.</p>
</section>
<section><h2>Market charts</h2><div class="gallery">{cards}</div></section>
<section><h2>France and the United States, year by year</h2>
<p>{comparisons} The annual table shows when point growth ran ahead of fleet growth and how much density changed.
Each year's growth compares with the preceding year.</p>
<div class="table"><table><caption>SQL output, annual changes from 2021 to 2024</caption>
<thead><tr><th scope="col">Market and year</th><th scope="col">Points per 1,000 cars</th>
<th scope="col">Points growth</th><th scope="col">Fleet growth</th>
<th scope="col">Change in density</th></tr></thead><tbody>{rows}</tbody></table></div>
<p><a href="../sql/france_us_drilldown.sql">Read the SQL</a></p></section>
<section><h2>Data and validation</h2>
<p>A row represents one market and year. The extract contains {quality["country_years"]} rows,
covering {quality["countries"]} markets. The input checks found {quality["invalid_denominators"]} invalid
growth or density denominators and {quality["invalid_shares"]} invalid sales shares.
SQLite and pandas agree on the market summaries and the France–US comparison.</p>
<p>Sales and stock counts add the BEV and PHEV categories from the same historical workbook.
Sales share comes directly from the IEA. Public points combine the workbook's slow and fast series.
Charging density divides those points by electric passenger-car stock and multiplies by 1,000.
The source rounds values, so sums and derived ratios are approximate.</p>
<p>National density measures charging positions relative to cars. Comparing local access would
require charger locations, power, reliability, utilisation and home charging data.
The descriptive comparisons cannot identify what caused changes in adoption.</p>
<p><a href="../DATA_SOURCES.md">See workbook revision, data definitions and validation steps</a></p>
<p>Data source: <a href="{SOURCE}">IEA (2025), Global EV Outlook 2025, EV data by country</a>,
licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
Extracted, reshaped and analysed by valeria134340. This is a work derived by valeria134340 from IEA material and valeria134340 is solely liable and responsible for this derived work. The derived work is not endorsed by the IEA or its Member countries in any manner.</p>
</section></main></body></html>
"""
    (destination / "index.html").write_text(page, encoding="utf-8")
