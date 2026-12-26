"""Build every chart, the interactive dashboard and the data story.

    python main.py            # use the saved data snapshot
    python main.py --refresh  # download the latest data first
"""
import argparse

from src.charts import ALL_CHARTS
from src.dashboard import build_dashboard
from src.data import ROOT, load_data
from src.story import write_story
from src.style import apply_style


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="download the latest data")
    args = parser.parse_args()
    apply_style()
    df = load_data(refresh=args.refresh)
    for chart in ALL_CHARTS:
        chart(df, ROOT / "images")
        print("chart:", chart.__name__)
    build_dashboard(df, ROOT / "dashboard" / "index.html")
    numbers = write_story(df, ROOT / "reports" / "data_story.md")
    print("dashboard and data story written")
    for key, value in numbers.items():
        print(f"  {key}: {value:.2f}")


if __name__ == "__main__":
    main()
