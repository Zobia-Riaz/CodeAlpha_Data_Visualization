"""Static charts (Matplotlib and Seaborn). Each function saves one PNG."""
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator

from .data import FIRST_YEAR, LAST_YEAR, countries
from .insights import GDP_END, PEAK_BASE, decoupling_table, fuel_mix, headline_numbers, series
from .style import AQUA, BLUE, GREY, INK, MAGENTA, MUTED, ORANGE, YELLOW, figure, save

FUEL_COLORS = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA]
SHORT = {"European Union (27)": "EU (27)"}


def _stacked_fuels(ax, mix, unit=1.0):
    ax.stackplot(mix.index, (mix / unit).T, labels=mix.columns, colors=FUEL_COLORS,
                 edgecolor="white", linewidth=1)
    ax.set_xlim(FIRST_YEAR, LAST_YEAR)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))  # whole years only
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, (mix.sum(axis=1).max() / unit) * 1.2)  # headroom keeps the legend off the data
    ax.legend(loc="upper left", ncols=5, frameon=False, fontsize=9.5,
              handlelength=1.2, columnspacing=1)


def global_trend(df, out: Path):
    n = headline_numbers(df)
    fig, ax = figure(f"Global CO2 is up {n['world_growth']:.0f}% since {FIRST_YEAR}",
                     "Annual emissions by source, billion tonnes")
    mix = fuel_mix(df, "World")
    _stacked_fuels(ax, mix, unit=1000)
    for year in (FIRST_YEAR, LAST_YEAR):
        total = mix.loc[year].sum() / 1000
        ax.annotate(f"{total:.1f}", (year, total), xytext=(0, 6), textcoords="offset points",
                    ha="center", fontweight="bold")
    save(fig, out / "01_global_trend.png")


def top_emitters(df, out: Path):
    n = headline_numbers(df)
    top = countries(df).query("year == @LAST_YEAR").nlargest(10, "co2").iloc[::-1]
    fig, ax = figure(f"Three countries emit {n['top3_share']:.0f}% of the world's CO2",
                     f"Ten largest emitters in {LAST_YEAR}, billion tonnes (share of global total)")
    colors = [BLUE if i >= 7 else GREY for i in range(10)]
    bars = ax.barh(top["country"], top["co2"] / 1000, color=colors, height=0.65)
    ax.bar_label(bars, padding=5, labels=[
        f"{v / 1000:.1f}  ({s:.1f}%)" for v, s in zip(top["co2"], top["share_global_co2"])])
    ax.set_xlim(0, 15)
    ax.grid(axis="y", visible=False)
    save(fig, out / "02_top_emitters.png")


def share_shift(df, out: Path):
    fig, ax = figure("The centre of emissions has moved to Asia",
                     "Share of global CO2, %")
    for name, color in zip(["China", "United States", "India", "European Union (27)"],
                           [BLUE, ORANGE, AQUA, YELLOW]):
        s = series(df, name)["share_global_co2"]
        ax.plot(s.index, s, color=color, linewidth=2.4, label=SHORT.get(name, name))
        ax.annotate(f"{SHORT.get(name, name)} {s.iloc[-1]:.0f}%", (LAST_YEAR, s.iloc[-1]),
                    xytext=(8, 0), textcoords="offset points", va="center")
    ax.set_xlim(FIRST_YEAR, LAST_YEAR + 7)
    ax.set_xticks(range(FIRST_YEAR, LAST_YEAR, 3))
    ax.set_ylim(0, 35)
    ax.legend(frameon=False, loc="upper left", ncols=4)
    save(fig, out / "03_share_shift.png")


def per_capita(df, out: Path):
    n = headline_numbers(df)
    names = ["Saudi Arabia", "United States", "Russia", "China", "Japan", "Germany",
             "European Union (27)", "World", "India", "Pakistan", "Bangladesh", "Nigeria"]
    data = df[(df["year"] == LAST_YEAR) & df["country"].isin(names)].sort_values("co2_per_capita")
    fig, ax = figure(f"Pakistan emits {n['pak_pc']:.1f} t per person; the world average is {n['world_pc']:.1f} t",
                     f"CO2 per person in {LAST_YEAR}, tonnes (selected economies)")
    colors = [ORANGE if c == "Pakistan" else BLUE if c == "World" else GREY for c in data["country"]]
    bars = ax.barh([SHORT.get(c, c) for c in data["country"]], data["co2_per_capita"],
                   color=colors, height=0.65)
    ax.bar_label(bars, fmt="%.1f", padding=5)
    ax.grid(axis="y", visible=False)
    save(fig, out / "04_per_capita.png")


def per_capita_heatmap(df, out: Path):
    top = countries(df).query("year == @LAST_YEAR").nlargest(15, "co2")["country"]
    years = [FIRST_YEAR, 2009, 2012, 2015, 2018, 2021, 2023, LAST_YEAR]
    table = (df[df["country"].isin(top) & df["year"].isin(years)]
             .pivot(index="country", columns="year", values="co2_per_capita")
             .sort_values(LAST_YEAR, ascending=False))
    fig, ax = figure("Per-person emissions are moving in opposite directions",
                     "Tonnes of CO2 per person, 15 largest emitters", size=(10, 7.5))
    cmap = LinearSegmentedColormap.from_list("blues", ["#eef5fd", BLUE, "#0d366b"])
    sns.heatmap(table, annot=True, fmt=".1f", cmap=cmap, linewidths=2, cbar=False, ax=ax)
    ax.set(xlabel="", ylabel="")
    ax.tick_params(length=0)
    save(fig, out / "05_per_capita_heatmap.png")


def decoupling(df, out: Path):
    table = decoupling_table(df)
    n, total = int(table["decoupled"].sum()), len(table)
    fig, ax = figure(f"{n} of {total} large countries grew their economy and cut CO2",
                     f"Change {PEAK_BASE}-{GDP_END}, countries with over 10 million people", size=(10, 7))
    table["group"] = table["decoupled"].map({True: "GDP up, CO2 down", False: "Other"})
    sns.scatterplot(table, x="gdp_change", y="co2_change", hue="group", s=70, ax=ax,
                    palette={"GDP up, CO2 down": AQUA, "Other": GREY}, edgecolor="white")
    ax.axhline(0, color=INK, linewidth=0.8)
    # Hand-placed label offsets (points) so names in the crowded area do not collide.
    offsets = {"France": (-45, -34), "Germany": (-30, -55), "United Kingdom": (55, -32),
               "United States": (40, -18), "China": (8, 10), "India": (8, 8), "Pakistan": (-20, 45)}
    for name, offset in offsets.items():
        if name in table.index:
            row = table.loc[name]
            ax.annotate(name, (row["gdp_change"], row["co2_change"]), xytext=offset,
                        textcoords="offset points", fontsize=9.5,
                        arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.7})
    ax.set_ylim(-200, table["co2_change"].max() * 1.08)
    ax.set(xlabel="GDP change (%)", ylabel="CO2 change (%)")
    ax.legend(title="", frameon=False, loc="upper left")
    save(fig, out / "06_decoupling.png")


def pakistan_mix(df, out: Path):
    n = headline_numbers(df)
    fig, ax = figure(f"Oil and gas make up {n['pak_oil_gas']:.0f}% of Pakistan's CO2",
                     "Pakistan's annual emissions by source, million tonnes")
    _stacked_fuels(ax, fuel_mix(df, "Pakistan"))
    save(fig, out / "07_pakistan_mix.png")


def overview(df, out: Path):
    """Single-image summary dashboard: four headline figures and four panels."""
    n = headline_numbers(df)
    fig = plt.figure(figsize=(14, 10))
    grid = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.28,
                            left=0.07, right=0.97, top=0.72, bottom=0.05)
    fig.text(0.03, 0.965, "World CO2 Emissions Dashboard", fontsize=22, fontweight="bold", va="top")
    fig.text(0.03, 0.918, f"{FIRST_YEAR}-{LAST_YEAR}  |  Our World in Data (CC BY 4.0)  |  fossil fuels and industry",
             color=MUTED, va="top")

    tiles = [
        (f"{n['world_latest_gt']:.1f} Gt", f"global CO2 in {LAST_YEAR}"),
        (f"+{n['world_growth']:.0f}%", f"growth since {FIRST_YEAR}"),
        (f"{n['top3_share']:.0f}%", "from the top 3 countries"),
        (f"{n['pak_pc']:.1f} t", f"per person in Pakistan (world {n['world_pc']:.1f})"),
    ]
    for x, (value, label) in zip([0.03, 0.28, 0.53, 0.76], tiles):
        fig.text(x, 0.855, value, fontsize=28, fontweight="bold", va="top")
        fig.text(x, 0.795, label, color=MUTED, va="top")

    ax = fig.add_subplot(grid[0, 0])
    _stacked_fuels(ax, fuel_mix(df, "World"), unit=1000)
    ax.set_title("Emissions by source (Gt)", loc="left", fontweight="bold")

    ax = fig.add_subplot(grid[0, 1])
    top = countries(df).query("year == @LAST_YEAR").nlargest(8, "co2").iloc[::-1]
    ax.barh(top["country"], top["co2"] / 1000, color=BLUE, height=0.65)
    ax.grid(axis="y", visible=False)
    ax.set_title(f"Largest emitters, {LAST_YEAR} (Gt)", loc="left", fontweight="bold")

    ax = fig.add_subplot(grid[1, 0])
    for name, color in zip(["China", "United States", "India", "European Union (27)"],
                           [BLUE, ORANGE, AQUA, YELLOW]):
        s = series(df, name)["share_global_co2"]
        ax.plot(s.index, s, color=color, linewidth=2.2, label=SHORT.get(name, name))
    ax.set_ylim(0, 40)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.legend(frameon=False, ncols=4, fontsize=9, loc="upper left")
    ax.set_title("Share of global CO2 (%)", loc="left", fontweight="bold")

    ax = fig.add_subplot(grid[1, 1])
    _stacked_fuels(ax, fuel_mix(df, "Pakistan"))
    ax.set_title("Pakistan by source (Mt)", loc="left", fontweight="bold")
    save(fig, out / "00_overview_dashboard.png")


ALL_CHARTS = [overview, global_trend, top_emitters, share_shift, per_capita,
              per_capita_heatmap, decoupling, pakistan_mix]
