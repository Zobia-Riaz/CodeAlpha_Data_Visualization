"""Every number quoted in the charts and the data story is calculated here."""
import pandas as pd

from .data import FIRST_YEAR, LAST_YEAR, SOURCES, countries

PEAK_BASE, GDP_END = FIRST_YEAR, 2022  # GDP in this dataset ends in 2022


def series(df: pd.DataFrame, name: str) -> pd.DataFrame:
    return df[df["country"] == name].set_index("year")


def decoupling_table(df: pd.DataFrame) -> pd.DataFrame:
    """Change in GDP and CO2, 2006-2022, for countries with over 10 million people."""
    c = countries(df)
    start = c[c["year"] == PEAK_BASE].set_index("country")
    end = c[c["year"] == GDP_END].set_index("country")
    end = end[end["population"] > 1e7]
    out = end[["gdp", "co2"]].join(start[["gdp", "co2"]], rsuffix="_start").dropna()
    out["gdp_change"] = (out["gdp"] / out["gdp_start"] - 1) * 100
    out["co2_change"] = (out["co2"] / out["co2_start"] - 1) * 100
    out["decoupled"] = (out["gdp_change"] > 0) & (out["co2_change"] < 0)
    return out


def headline_numbers(df: pd.DataFrame) -> dict:
    world, pak = series(df, "World"), series(df, "Pakistan")
    latest = countries(df).query("year == @LAST_YEAR")
    top10 = latest.nlargest(10, "co2")
    dec = decoupling_table(df)
    coal_rise = world.loc[LAST_YEAR, "coal_co2"] - world.loc[FIRST_YEAR, "coal_co2"]
    return {
        "world_latest_gt": world.loc[LAST_YEAR, "co2"] / 1000,
        "world_first_gt": world.loc[FIRST_YEAR, "co2"] / 1000,
        "world_growth": (world.loc[LAST_YEAR, "co2"] / world.loc[FIRST_YEAR, "co2"] - 1) * 100,
        "coal_share": world.loc[LAST_YEAR, "coal_co2"] / world.loc[LAST_YEAR, "co2"] * 100,
        "coal_of_rise": coal_rise / (world.loc[LAST_YEAR, "co2"] - world.loc[FIRST_YEAR, "co2"]) * 100,
        "top3_share": top10["share_global_co2"].head(3).sum(),
        "top10_share": top10["share_global_co2"].sum(),
        "world_pc": world.loc[LAST_YEAR, "co2_per_capita"],
        "pak_pc": pak.loc[LAST_YEAR, "co2_per_capita"],
        "pak_share": pak.loc[LAST_YEAR, "share_global_co2"],
        "pak_growth": (pak.loc[LAST_YEAR, "co2"] / pak.loc[FIRST_YEAR, "co2"] - 1) * 100,
        "pak_oil_gas": (pak.loc[LAST_YEAR, "oil_co2"] + pak.loc[LAST_YEAR, "gas_co2"])
        / pak.loc[LAST_YEAR, "co2"] * 100,
        "pak_coal_first": pak.loc[FIRST_YEAR, "coal_co2"] / pak.loc[FIRST_YEAR, "co2"] * 100,
        "pak_coal_latest": pak.loc[LAST_YEAR, "coal_co2"] / pak.loc[LAST_YEAR, "co2"] * 100,
        "decoupled": int(dec["decoupled"].sum()),
        "decoupling_total": len(dec),
    }


def fuel_mix(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Coal, oil, gas, cement and 'other' (flaring + other industry) in million tonnes."""
    s = series(df, name)[SOURCES].fillna(0)
    return pd.DataFrame({
        "Coal": s["coal_co2"], "Oil": s["oil_co2"], "Gas": s["gas_co2"],
        "Cement": s["cement_co2"], "Other": s["flaring_co2"] + s["other_industry_co2"],
    })
