<div align="center">

#  World CO₂ Emissions: Data Visualization

**CodeAlpha Data Analytics Internship · Data Visualization task**

![Python](https://img.shields.io/badge/Python-3.10%2B-257de0)
![Matplotlib](https://img.shields.io/badge/Matplotlib-charts-f47230)
![Seaborn](https://img.shields.io/badge/Seaborn-statistics-00b894)
![Plotly](https://img.shields.io/badge/Plotly-interactive-6a4ce2)

</div>

Who emits the world's CO₂, what is changing, and where could action matter most?
This project turns 2006–2025 data from [Our World in Data](https://github.com/owid/co2-data)
into charts, two dashboards and a short [data story](reports/data_story.md).

![Overview dashboard](images/00_overview_dashboard.png)

##  Task requirements

| Requirement | Where |
|---|---|
| Turn raw data into charts, graphs and dashboards | [`images/`](images), [`dashboard/`](dashboard) |
| Use Matplotlib and Seaborn | [`src/charts.py`](src/charts.py), plus Plotly for the interactive view |
| Design clear visuals that reveal insights | Titles state the finding, one consistent palette |
| Data story that supports decisions | [`reports/data_story.md`](reports/data_story.md) |
| Portfolio of visualizations | [Gallery](#gallery) |

##  Key insights

| Finding | Value |
|---|---|
| Global CO₂ in 2025 | **39.0 Gt** (+28% since 2006) |
| Share from China, United States and India | **53%** |
| Pakistan per person vs world average | **0.8 t vs 4.7 t** |
| Large countries with GDP up and CO₂ down, 2006–2022 | **21 of 91** |

##  Gallery

| | |
|---|---|
| ![](images/01_global_trend.png) | ![](images/02_top_emitters.png) |
| ![](images/03_share_shift.png) | ![](images/04_per_capita.png) |
| ![](images/05_per_capita_heatmap.png) | ![](images/06_decoupling.png) |
| ![](images/07_pakistan_mix.png) | |

##  Interactive dashboard

A world map, fuel trends and a country explorer. Download [`dashboard/index.html`](dashboard/index.html)
and open it in a browser (an internet connection is needed to load the chart library and map).

![Interactive dashboard preview](images/dashboard_preview.png)

##  Run it

```bash
pip install -r requirements.txt
python main.py              # builds charts, dashboard and data story
python main.py --refresh    # downloads the latest data first

pip install -r requirements-dev.txt
python -m pytest            # data checks
```

`--refresh` keeps the study period at 2006–2025. Published figures can be revised,
so the summary table above reflects the snapshot saved in this repository.

##  Structure

```
├── main.py              # runs the whole pipeline
├── src/                 # data, insights, charts, dashboard, story, style
├── data/co2_clean.csv   # cleaned data (also loads directly into Tableau or Power BI)
├── images/              # exported charts
├── dashboard/           # interactive HTML dashboard
├── reports/             # data story
└── tests/               # data checks
```

##  Design choices

- Chart titles state the finding.
- One consistent, colour-blind-conscious palette; highlight colour only where it carries meaning.
- Bar charts start at zero; no dual axes.

##  Limitations

- Covers fossil fuel and industry CO₂ only: no land-use change or other greenhouse gases.
- Emissions are counted where they occur, not where goods are consumed.
- GDP data ends in 2022.
- 2025 figures are early estimates and may be revised.
- The decoupling chart shows a pattern, not its cause.

##  Data licence

Data: Our World in Data, based on the Global Carbon Project and other sources,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data here is filtered to selected columns and years.

##  Author

**Zobia Riaz** · [GitHub](https://github.com/Zobia-Riaz)
