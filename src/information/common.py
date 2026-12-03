"""Shared plotting style and paths for the Information series figures."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]          # math-blog/
SRC = Path(__file__).resolve().parent

BLUE, ORANGE, PURPLE, GREEN, GREY = "#1f5fa8", "#d9622b", "#7b4fa3", "#2e8b57", "#777777"

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "legend.frameon": False,
})


def out(section: str, slug: str, name: str) -> Path:
    p = ROOT / section / slug
    p.mkdir(parents=True, exist_ok=True)
    return p / name


def save(fig, section, slug, name):
    path = out(section, slug, name)
    fig.savefig(path)
    plt.close(fig)
    print("wrote", path.relative_to(ROOT))
