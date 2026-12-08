"""Build the six-market powertrain and England charging addenda."""
from argparse import ArgumentParser
from contextlib import closing
from pathlib import Path
import re
import sqlite3
import sys
from xml.etree.ElementTree import iterparse
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "extensions"
sys.path.insert(0, str(ROOT))

import atlas
from presentation import PANEL, TEXT, MUTED, EDGE, PURPLE, MINT
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np
import pandas as pd

ENGLISH_AUTHORITY = re.compile(r"E0[6-9]\d{6}")


def tag(area, name):
    return f"{{urn:oasis:names:tc:opendocument:xmlns:{area}:1.0}}{name}"


TABLE = tag("table", "table")
ROW = tag("table", "table-row")
TEXT_NODE = tag("text", "p")
TABLE_NAME = tag("table", "name")
REPEAT = tag("table", "number-columns-repeated")
NUMBER = tag("office", "value")


def ods_rows(path, sheet, width):
    """Read the required cells at the start of each row with bounded memory."""
    stack = []
    active = False
    with ZipFile(path) as ods, ods.open("content.xml") as stream:
        for action, node in iterparse(stream, events=("start", "end")):
            if action == "start":
                stack.append(node)
                if node.tag == TABLE:
                    active = node.get(TABLE_NAME) == sheet
                continue

            if node.tag == ROW:
                if active:
                    values = []
                    for cell in node:
                        value = cell.get(NUMBER)
                        if value is None:
                            value = " ".join("".join(p.itertext()) for p in cell.iter(TEXT_NODE))
                        count = min(int(cell.get(REPEAT, "1")), width - len(values))
                        values.extend([value] * count)
                        if len(values) == width:
                            break
                    yield values + [""] * (width - len(values))
                stack[-2].remove(node)
            elif node.tag == TABLE and active:
                return
            stack.pop()
    raise ValueError(f"Worksheet {sheet!r} could not be read from {path.name}.")


def england_inputs(charging_path, vehicle_path):
    chargers = []
    for row in ods_rows(charging_path, "EVCI0102a", 5):
        if row[0] == "Local authority code":
            assert row[4].startswith("1 July 2026"), row
        if ENGLISH_AUTHORITY.fullmatch(row[0]):
            chargers.append((row[0], row[1], int(row[4])))
    cars = []
    for row in ods_rows(vehicle_path, "VEH0142", 8):
        if row[0] == "Units":
            assert row[7] == "2026 Q2", row
        if row[1:3] == ["Cars", "Total"] and ENGLISH_AUTHORITY.fullmatch(row[5]):
            if row[3] in ("Total", "Company", "Private"):
                cars.append((row[5], row[3], int(row[7])))
    by_keeper = pd.DataFrame(cars, columns=["code", "keeper", "count"]).pivot(
        index="code", columns="keeper", values="count")
    by_keeper = by_keeper.rename(columns={
        "Total": "plug_in_cars", "Company": "company_cars", "Private": "private_cars",
    })[["plug_in_cars", "company_cars", "private_cars"]].reset_index()
    assert by_keeper.notna().all().all()
    assert (by_keeper.plug_in_cars == by_keeper.company_cars + by_keeper.private_cars).all()
    return (
        pd.DataFrame(chargers, columns=["code", "authority", "public_chargers"]),
        by_keeper,
    )


def england_join(chargers, cars):
    assert not chargers.empty and not cars.empty
    assert chargers.code.is_unique and cars.code.is_unique
    assert chargers.public_chargers.ge(0).all() and cars.plug_in_cars.gt(0).all()
    expected = chargers.merge(cars, on="code", how="outer", indicator=True, validate="one_to_one")
    coverage = expected["_merge"].value_counts().to_dict()
    expected = expected.loc[expected["_merge"].eq("both")].drop(columns="_merge")
    expected["chargers_per_1000_cars"] = 1000 * expected.public_chargers / expected.plug_in_cars
    expected["chargers_per_1000_private_cars"] = (
        1000 * expected.public_chargers / expected.private_cars.replace(0, np.nan))
    with closing(sqlite3.connect(":memory:")) as connection:
        chargers.to_sql("public_charging", connection, index=False)
        cars.to_sql("licensed_cars", connection, index=False)
        result = pd.read_sql_query((OUT / "england_charging.sql").read_text(encoding="utf-8"), connection)
    pd.testing.assert_frame_equal(result.sort_values("code").reset_index(drop=True),
                                  expected.sort_values("code").reset_index(drop=True), check_dtype=False)
    return result, coverage


def vehicle_mix():
    source = atlas.validate(pd.read_csv(atlas.DATA))
    first, prior, last = (source[source.year.eq(year)].set_index("country")
                          for year in (2020, 2023, 2024))
    mix = pd.DataFrame(index=last.index)
    for fuel in ("bev", "phev"):
        sales = f"{fuel}_sales"
        mix[f"{fuel}_2024"] = last[sales]
        mix[f"{fuel}_change_2024"] = last[sales] - prior[sales]
        mix[f"{fuel}_change_2020_2024"] = last[sales] - first[sales]
    mix["net_change_2024"] = mix.bev_change_2024 + mix.phev_change_2024
    mix["bev_share_2024"] = 100 * mix.bev_2024 / last.ev_sales
    pd.testing.assert_series_equal(mix.net_change_2024, last.ev_sales-prior.ev_sales,
                                   check_names=False)
    mix.to_csv(OUT / "vehicle_mix.csv", float_format="%.6g")
    return mix


def plot(title, subtitle, credit, left=.12):
    fig, ax = plt.subplots(figsize=(10, 5.4), facecolor=PANEL)
    fig.subplots_adjust(left=left, right=.94, top=.75, bottom=.17)
    fig.text(.055, .92, title, fontsize=22, fontweight="bold", color=TEXT)
    fig.text(.055, .866, subtitle, fontsize=11, color=MUTED)
    fig.text(.055, .035, credit, fontsize=9, color=MUTED)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig, ax


def chart_mix(mix):
    fig, ax = plot("EV sales change by powertrain",
                   "Change since 2023 in battery electric and plug-in hybrid car sales",
                   "Data: IEA Global EV Outlook 2025 (CC BY 4.0)  /  Adaptation: valeria134340", left=.20)
    fig.subplots_adjust(bottom=.23)
    shown = mix.drop(index="China").sort_values("net_change_2024")
    positions = np.arange(len(shown))
    for column, offset, label, color in (("bev_change_2024", -.18, "Battery electric", PURPLE),
                                         ("phev_change_2024", .18, "Plug-in hybrid", MINT)):
        ax.barh(positions + offset, shown[column] / 1000, height=.32, label=label,
                color=color, edgecolor=EDGE, linewidth=.65)
    ax.set_yticks(positions, shown.index)
    ax.tick_params(axis="both", length=0, pad=6)
    ax.set_xlabel("Change in sales (thousand cars)")
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8))
    ax.axvline(0, color=EDGE, linewidth=.8)
    ax.grid(axis="x")
    fig.legend(loc="upper left", bbox_to_anchor=(.055,.827), ncols=2, frameon=False)
    cn = mix.loc["China"]
    fig.text(.055, .088,
             f"China, shown separately for scale: +{cn.bev_change_2024/1e6:.1f}m battery electric and +{cn.phev_change_2024/1e6:.1f}m plug-in hybrid.",
             fontsize=10, color=TEXT)
    fig.savefig(OUT / "ev-powertrain-growth.png", dpi=160, facecolor=PANEL)
    plt.close(fig)


def chart_england(frame):
    values = frame.chargers_per_1000_cars
    median = values.median()
    aggregate = 1000 * frame.public_chargers.sum() / frame.plug_in_cars.sum()
    fig, ax = plot("Public charging varies across England",
                   "Cumulative share of local authorities by public charging density",
                   "Sources: DfT EVCI0102a and DfT/DVLA VEH0142  /  1 July 2026 snapshot")
    sorted_values = np.sort(values.to_numpy())
    ranks = 100 * np.arange(1, len(sorted_values)+1) / len(sorted_values)
    ax.step(sorted_values, ranks, where="post", color=EDGE, linewidth=1.6)
    ax.fill_between(sorted_values, 0, ranks, step="post", color=PURPLE, alpha=.40)
    ax.axvline(median, color="#287D71", linestyle="--", label=f"Median authority: {median:.1f}")
    ax.axvline(aggregate, color="#89566B", linestyle=":", linewidth=2,
               label=f"Combined rate: {aggregate:.1f}")
    ax.set_xscale("symlog", linthresh=10)
    ax.set_xticks([0, 10, 20, 40, 80, 160, 320, 640], minor=False)
    ax.set_xticks([], minor=True)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}"))
    ax.set_xlim(0, max(75, sorted_values[-1] * 1.1))
    ax.set_ylim(0,100)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}%"))
    ax.set_ylabel("Share of local authorities")
    ax.set_xlabel("Public chargers per 1,000 plug-in cars (log scale above 10)")
    ax.grid(axis="y")
    fig.legend(loc="upper left", bbox_to_anchor=(.055,.827), ncols=2, frameon=False)
    fig.savefig(OUT / "england-charging-distribution.png", dpi=160, facecolor=PANEL)
    plt.close(fig)


def main():
    inputs = ROOT / "build" / "uk-charging"
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--charging", type=Path, default=inputs / "evci0102.ods")
    parser.add_argument("--vehicles", type=Path, default=inputs / "veh0142.ods")
    args = parser.parse_args()
    mix = vehicle_mix()
    charge, cars = england_inputs(args.charging, args.vehicles)
    england, coverage = england_join(charge, cars)
    england.to_csv(OUT / "england_charging.csv", index=False, float_format="%.6f")
    chart_mix(mix)
    chart_england(england)
    print(f"Join coverage: {coverage}")
    print(england.chargers_per_1000_cars.describe().to_string())
    print(england.iloc[list(range(4))+list(range(len(england)-4,len(england)))].to_string(index=False))
    print(f"Combined rate for matched authorities: {1000 * england.public_chargers.sum() / england.plug_in_cars.sum():.3f}")


if __name__ == "__main__":
    main()

