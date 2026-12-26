"""One shared visual style so every chart reads as part of the same report."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# Colour-blind-checked categorical order; assign in this order, never cycle.
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
GREY, INK, MUTED, GRID = "#c4c4c4", "#191919", "#666666", "#e8e8e8"
CREDIT = "Source: Our World in Data CO2 dataset (CC BY 4.0). Fossil fuels and industry; excludes land use."


def apply_style() -> None:
    sns.set_theme(style="white", font="DejaVu Sans")
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
        "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "font.size": 11,
        "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True,
    })


def figure(title: str, subtitle: str, size=(10, 6)):
    """Figure with a headline that states the finding and a subtitle that defines it."""
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    fig.get_layout_engine().set(rect=(0, 0.04, 1, 0.86), w_pad=0.2)
    fig.text(0.015, 0.975, title, fontsize=16, fontweight="bold", va="top")
    fig.text(0.015, 0.915, subtitle, fontsize=11, color=MUTED, va="top")
    fig.text(0.015, 0.012, CREDIT, fontsize=8.5, color=MUTED)
    return fig, ax


def save(fig, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)
