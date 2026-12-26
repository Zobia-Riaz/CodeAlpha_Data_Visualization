"""Write the data story from the calculated numbers, so text and charts always agree."""
from pathlib import Path

from .data import FIRST_YEAR, LAST_YEAR
from .insights import headline_numbers


def write_story(df, out: Path):
    n = headline_numbers(df)
    text = f"""# Data story: who emits, what is changing, and where to act

## 1. The total is still rising
World CO2 from fossil fuels and industry went from {n['world_first_gt']:.1f} to {n['world_latest_gt']:.1f} billion
tonnes between {FIRST_YEAR} and {LAST_YEAR} (+{n['world_growth']:.0f}%). Coal is {n['coal_share']:.0f}% of the
{LAST_YEAR} total and accounts for {n['coal_of_rise']:.0f}% of the increase.

![Global trend](../images/01_global_trend.png)

**Decision it supports:** replacing coal is the largest single lever.

## 2. Emissions are concentrated
The top three countries emit {n['top3_share']:.0f}% and the top ten {n['top10_share']:.0f}%.

![Top emitters](../images/02_top_emitters.png)
![Share shift](../images/03_share_shift.png)

**Decision it supports:** global progress depends heavily on a few large economies.

## 3. Totals and per-person figures tell different stories
![Per capita](../images/04_per_capita.png)
![Heatmap](../images/05_per_capita_heatmap.png)

**Decision it supports:** compare countries on both measures before setting targets.

## 4. Growth and lower emissions can happen together
{n['decoupled']} of {n['decoupling_total']} countries with over 10 million people raised GDP and lowered CO2
between 2006 and 2022.

![Decoupling](../images/06_decoupling.png)

**Decision it supports:** study what these countries changed. This chart does not show the cause,
and these are territorial emissions, so goods made abroad are not counted.

## 5. Spotlight: Pakistan
Pakistan emits {n['pak_share']:.2f}% of global CO2 and {n['pak_pc']:.1f} t per person
(world: {n['world_pc']:.1f} t). Total emissions rose {n['pak_growth']:.0f}% since {FIRST_YEAR}.
Oil and gas are {n['pak_oil_gas']:.0f}% of the total. Coal's share went from {n['pak_coal_first']:.0f}%
in {FIRST_YEAR} to {n['pak_coal_latest']:.0f}% in {LAST_YEAR}.

![Pakistan](../images/07_pakistan_mix.png)

**Suggestions to evaluate:** efficiency in oil and gas use (transport, power, homes) and
avoiding further growth in coal. These are starting points, not a costed policy analysis.

*{LAST_YEAR} figures are early estimates and may be revised.*
"""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return n
