"""Rebuild the six-market Atlas from the checked-in CC BY 4.0 extract."""
import argparse
from contextlib import closing
from hashlib import file_digest
import json
from pathlib import Path
import sqlite3

import pandas as pd

from presentation import render

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/iea_2025_six_markets.csv"
SOURCE_SHA256 = "309c6342bb730d1b565553b6f57f6ef7a5f436d164af81dbcc6a2dc8ab35699d"
YEARS = range(2020, 2025)
COUNTRIES = {"China": "China", "France": "France", "Germany": "Germany", "Norway": "Norway",
             "United Kingdom": "United Kingdom", "USA": "United States"}
FIELDS = {
    ("EV sales", "Cars", "BEV", "Vehicles"): "bev_sales",
    ("EV sales", "Cars", "PHEV", "Vehicles"): "phev_sales",
    ("EV stock", "Cars", "BEV", "Vehicles"): "bev_stock",
    ("EV stock", "Cars", "PHEV", "Vehicles"): "phev_stock",
    ("EV sales share", "Cars", "EV", "percent"): "sales_share_pct",
    ("EV stock share", "Cars", "EV", "percent"): "stock_share_pct",
    ("EV charging points", "EV", "Publicly available slow", "charging points"): "slow_points",
    ("EV charging points", "EV", "Publicly available fast", "charging points"): "fast_points",
}
KEYS = ["country", "year"]
METRICS = list(FIELDS.values())
SHARES = ["sales_share_pct", "stock_share_pct"]
COUNTS = [metric for metric in METRICS if metric not in SHARES]


def extract(path):
    from openpyxl import load_workbook

    with path.open("rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("Expected the pinned IEA 2025 v1.2 workbook. See DATA_SOURCES.md.")
    records = []
    with closing(load_workbook(path, read_only=True, data_only=True)) as workbook:
        rows = iter(workbook["GEVO_EV_2025"].values)
        if next(rows)[:8] != ("region_country", "category", "parameter", "mode",
                             "powertrain", "year", "unit", "value"):
            raise ValueError("Unexpected source headers.")
        for country, category, parameter, mode, power, year, unit, value, *_ in rows:
            field = FIELDS.get((parameter, mode, power, unit))
            if country in COUNTRIES and category == "Historical" and year in YEARS and field:
                records.append((COUNTRIES[country], year, field, value))
    tidy = pd.DataFrame(records, columns=[*KEYS, "field", "value"])
    return tidy.pivot(index=KEYS, columns="field", values="value").reset_index()[[*KEYS, *METRICS]]


def validate(frame):
    if list(frame.columns) != [*KEYS, *METRICS]:
        raise ValueError("Unexpected extract columns.")
    frame = frame.rename_axis(None, axis=1).copy()
    expected = {(country, year) for country in COUNTRIES.values() for year in YEARS}
    keys = list(frame[KEYS].itertuples(index=False, name=None))
    if len(keys) != len(expected) or set(keys) != expected:
        raise ValueError("Missing, unexpected or duplicated market-years.")
    frame[METRICS] = frame[METRICS].apply(pd.to_numeric, errors="raise")
    if frame[METRICS].isna().any().any() or frame[METRICS].isin([float("inf"), -float("inf")]).any().any():
        raise ValueError("Metrics must be finite and present.")
    if (frame[COUNTS] < 0).any().any() or not frame[SHARES].apply(lambda s: s.between(0, 100)).all().all():
        raise ValueError("Count or share outside permitted range.")
    frame["ev_sales"] = frame[["bev_sales", "phev_sales"]].sum(axis=1)
    frame["ev_stock"] = frame[["bev_stock", "phev_stock"]].sum(axis=1)
    frame["public_points"] = frame[["slow_points", "fast_points"]].sum(axis=1)
    if (frame[["ev_sales", "ev_stock", "public_points"]] <= 0).any().any():
        raise ValueError("Zero denominator.")
    frame["density"] = 1000 * frame["public_points"] / frame["ev_stock"]
    return frame.sort_values(KEYS).reset_index(drop=True)


def run_sql(frame):
    columns = [*KEYS, "ev_sales", "sales_share_pct", "ev_stock", "public_points"]
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("""CREATE TABLE market (
            country TEXT NOT NULL, year INTEGER NOT NULL, ev_sales REAL NOT NULL,
            sales_share_pct REAL NOT NULL, ev_stock REAL NOT NULL, public_points REAL NOT NULL,
            PRIMARY KEY (country, year)
        )""")
        db.executemany("INSERT INTO market VALUES (?, ?, ?, ?, ?, ?)",
                       frame[columns].itertuples(index=False, name=None))
        quality, summary, drilldown = (
            pd.read_sql_query((ROOT / "sql" / name).read_text(encoding="utf-8"), db)
            for name in ("quality_checks.sql", "market_comparison.sql", "france_us_drilldown.sql")
        )
        if db.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError("SQLite integrity check failed.")

    first, prior, last = (frame.loc[frame["year"].eq(year)].set_index("country")
                          for year in (2020, 2023, 2024))
    expected = last[["ev_sales", "sales_share_pct"]].assign(
        sales_yoy_pct=(last.ev_sales / prior.ev_sales - 1) * 100,
        stock_growth_pct=(last.ev_stock / first.ev_stock - 1) * 100,
        point_growth_pct=(last.public_points / first.public_points - 1) * 100,
        density_start=first.density, density_end=last.density,
    )
    pd.testing.assert_frame_equal(summary.set_index("country").sort_index(),
                                  expected.sort_index(), check_dtype=False, atol=1e-10, rtol=1e-10)
    subset = frame.loc[frame["country"].isin(["France", "United States"])].reset_index(drop=True)
    by_country = subset.groupby("country")
    point_growth = by_country["public_points"].pct_change(fill_method=None) * 100
    stock_growth = by_country["ev_stock"].pct_change(fill_method=None) * 100
    expected_drilldown = subset[drilldown.columns[:5]].assign(
        points_yoy_pct=point_growth, stock_yoy_pct=stock_growth,
        growth_gap_pp=point_growth - stock_growth, density_change=by_country["density"].diff(),
    )
    pd.testing.assert_frame_equal(drilldown, expected_drilldown, check_dtype=False, atol=1e-10, rtol=1e-10)
    return quality.iloc[0].to_dict(), summary, drilldown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, help="Cross-check the extract against the pinned IEA workbook")
    args = parser.parse_args()
    frame = validate(pd.read_csv(DATA))
    if args.workbook:
        pd.testing.assert_frame_equal(frame, validate(extract(args.workbook)), check_dtype=False)
    quality, summary, drilldown = run_sql(frame)
    report = ROOT / "report"
    report.mkdir(exist_ok=True)
    render(frame, summary, drilldown, quality, report)
    print(json.dumps(quality, indent=2))
    print("Checked 240 source observations. SQL and pandas agree on all market summaries and drill-down rows.")
    print(report / "index.html")


if __name__ == "__main__":
    main()
