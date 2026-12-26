"""Interactive Plotly dashboard written to a single HTML page."""
from pathlib import Path

import plotly.graph_objects as go

from .data import FIRST_YEAR, LAST_YEAR, countries
from .insights import fuel_mix, headline_numbers, series
from .style import AQUA, BLUE, CREDIT, GRID, MAGENTA, ORANGE, YELLOW

CONFIG = {"responsive": True, "displayModeBar": False}


def _layout(fig, height=420):
    fig.update_layout(template="plotly_white", height=height, font_family="system-ui, sans-serif",
                      margin=dict(l=45, r=15, t=45, b=40),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom"))
    fig.update_yaxes(gridcolor=GRID)
    return fig


def _world_map(df):
    d = countries(df).query("year == @LAST_YEAR").dropna(subset=["co2_per_capita"])
    fig = go.Figure(go.Choropleth(
        locations=d["iso_code"], z=d["co2_per_capita"].clip(upper=20), text=d["country"],
        customdata=d["co2_per_capita"], colorscale=[[0, "#eef5fd"], [0.5, BLUE], [1, "#0d366b"]],
        hovertemplate="<b>%{text}</b><br>%{customdata:.1f} t per person<extra></extra>",
        colorbar=dict(title="tonnes per person", orientation="h", thickness=10, len=0.8,
                      y=0, yanchor="top", title_side="top")))
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                    fitbounds=False, center=dict(lon=0, lat=0), projection_rotation=dict(lon=0),
                    lonaxis_range=[-180, 180], lataxis_range=[-58, 85])
    _layout(fig, 420)
    fig.update_layout(margin=dict(l=0, r=0, t=12, b=80))
    return fig


def _fuels(df):
    mix = fuel_mix(df, "World") / 1000
    fig = go.Figure()
    for col, color in zip(mix.columns, [BLUE, ORANGE, AQUA, YELLOW, MAGENTA]):
        fig.add_scatter(x=mix.index, y=mix[col], name=col, stackgroup="one",
                        line=dict(width=1, color="white"), fillcolor=color,
                        marker_color=color, hovertemplate="%{y:.1f} Gt")
    fig.update_layout(hovermode="x unified")
    return _layout(fig)


def _explorer(df):
    """Pick any country from the menu to see its per-person emissions."""
    world = series(df, "World")["co2_per_capita"]
    names = sorted(countries(df).dropna(subset=["co2_per_capita"])["country"].unique())
    first = series(df, "Pakistan")["co2_per_capita"]
    fig = go.Figure()
    fig.add_scatter(x=first.index, y=first, name="Pakistan", line=dict(color=ORANGE, width=3))
    fig.add_scatter(x=world.index, y=world, name="World average", line=dict(color=BLUE, width=2, dash="dot"))
    buttons = []
    for name in names:
        s = series(df, name)["co2_per_capita"].dropna()
        buttons.append(dict(label=name, method="restyle",
                            args=[{"x": [s.index.tolist()], "y": [s.round(3).tolist()], "name": name}, [0]]))
    fig.update_layout(updatemenus=[dict(buttons=buttons, active=names.index("Pakistan"),
                                        x=1, xanchor="right", y=1.18, yanchor="bottom")],
                      hovermode="x unified")
    fig.update_yaxes(rangemode="tozero", title="tonnes per person")
    _layout(fig, 470)
    fig.update_layout(margin_t=100)
    return fig


def build_dashboard(df, out: Path, plotly_js="cdn"):
    n = headline_numbers(df)
    tiles = [(f"{n['world_latest_gt']:.1f} Gt", f"Global CO2, {LAST_YEAR}"),
             (f"+{n['world_growth']:.0f}%", f"Growth since {FIRST_YEAR}"),
             (f"{n['top3_share']:.0f}%", "From the top 3 countries"),
             (f"{n['decoupled']} / {n['decoupling_total']}", "Large countries: GDP up, CO2 down (2006-22)")]
    panels = [("Where emissions per person are highest", f"{LAST_YEAR}; colour scale capped at 20 t", _world_map(df)),
              ("What the world burns", "Billion tonnes by source", _fuels(df)),
              ("Country explorer", "Choose a country and compare it with the world average", _explorer(df))]
    cards = "".join(f'<div class="tile"><b>{v}</b><span>{t}</span></div>' for v, t in tiles)
    sections = []
    for i, (title, note, fig) in enumerate(panels):
        html = fig.to_html(full_html=False, include_plotlyjs=plotly_js if i == 0 else False, config=CONFIG)
        sections.append(f"<section><h2>{title}</h2><p>{note}</p>{html}</section>")
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>World CO2 Dashboard</title>
<style>
body{{font-family:system-ui,sans-serif;margin:0;background:#f5f6f8;color:#191919}}
main{{max-width:1080px;margin:auto;padding:24px 16px}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}}
.tile,section{{background:#fff;border:1px solid #e8e8e8;border-radius:12px;padding:16px}}
.tile b{{display:block;font-size:2rem}} span,p,footer{{color:#666}}
section{{margin-top:16px;min-width:0}} h2{{margin:0;font-size:1.15rem}} p{{margin:4px 0}}
footer{{font-size:.8rem;margin-top:16px}}
</style></head><body><main>
<h1>World CO2 Emissions Dashboard</h1>
<div class="tiles">{cards}</div>
{"".join(sections)}
<footer>{CREDIT}</footer>
</main></body></html>"""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
