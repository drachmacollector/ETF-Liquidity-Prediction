"""One look for all report figures (static PNG, light background)."""

from __future__ import annotations

SERIES = ("#257de0", "#f47230", "#00b894")  # fixed order: first, second, third series
INK, MUTED, GRID, AXIS, NEUTRAL = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#9c9c9c"
UP, DOWN = "#257de0", "#ec4647"  # signed contributions, always with a printed value


def pyplot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": MUTED, "text.color": INK,
            "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
            "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.7,
            "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left", "lines.linewidth": 2,
            "figure.facecolor": "white", "savefig.dpi": 130, "legend.frameon": False,
        }
    )  # fmt: skip
    return plt


def save(fig, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path)
    pyplot().close(fig)
