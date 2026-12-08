"""One consistent chart style for every figure (slides + report)."""

from pathlib import Path

import matplotlib.pyplot as plt

FIGURES = Path(__file__).resolve().parents[1] / "figures"

BLUE = "#257de0"      # series 1 (train / normal)
ORANGE = "#f47230"    # series 2 (test / attack)
GRAY = "#9c9c9c"      # secondary / context
TEXT = "#191919"
TEXT_2 = "#666666"


def use_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight",
        "figure.facecolor": "white", "axes.facecolor": "white",
        "axes.edgecolor": "#d0d0d0", "axes.labelcolor": TEXT_2,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#ececec", "grid.linewidth": 0.8,
        "axes.axisbelow": True, "xtick.color": TEXT_2, "ytick.color": TEXT_2,
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlecolor": TEXT,
        "axes.titlelocation": "left", "font.size": 10, "legend.frameon": False,
    })


def save(fig, name: str) -> Path:
    FIGURES.mkdir(exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.savefig(path)
    return path
