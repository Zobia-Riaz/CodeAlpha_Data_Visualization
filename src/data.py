"""Load, clean and save the Our World in Data CO2 dataset."""
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
CLEAN_PATH = ROOT / "data" / "co2_clean.csv"
FIRST_YEAR, LAST_YEAR = 1990, 2024
SOURCES = ["coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2", "other_industry_co2"]
COLUMNS = ["country", "iso_code", "year", "population", "gdp", "co2", "co2_per_capita",
           "share_global_co2", *SOURCES]
AGGREGATES = ["World", "European Union (27)"]


def build_clean_data() -> pd.DataFrame:
    """Download the raw file and keep countries (plus World and EU) for the study period."""
    raw_path = ROOT / "data" / "raw" / "owid-co2-data.csv"
    if not raw_path.exists():
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        urlretrieve(URL, raw_path)
    raw = pd.read_csv(raw_path)
    # Real countries have a 3-letter ISO code; regions and income groups do not.
    is_country = raw["iso_code"].str.len().eq(3)
    keep = (is_country | raw["country"].isin(AGGREGATES)) & raw["year"].between(FIRST_YEAR, LAST_YEAR)
    clean = raw.loc[keep, COLUMNS].dropna(subset=["co2"]).sort_values(["country", "year"])
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN_PATH, index=False)
    return clean


def load_data(refresh: bool = False) -> pd.DataFrame:
    """Use the committed snapshot so results are reproducible; rebuild only when asked."""
    if refresh or not CLEAN_PATH.exists():
        return build_clean_data()
    return pd.read_csv(CLEAN_PATH)


def countries(df: pd.DataFrame) -> pd.DataFrame:
    return df[~df["country"].isin(AGGREGATES)]
