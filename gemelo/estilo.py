"""Estilo común de las gráficas. Paleta validada para visión tricromática y daltonismo."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SUPERFICIE = "#ffffff"
TEXTO = "#191919"
TEXTO_SUAVE = "#666666"
REJILLA = "#e4e4e4"

SERIE_1 = "#257de0"   # azul
SERIE_2 = "#f47230"   # naranja
SERIE_3 = "#00b894"   # aqua
REFERENCIA = "#9c9c9c"


def aplicar():
    plt.rcParams.update({
        "figure.facecolor": SUPERFICIE,
        "axes.facecolor": SUPERFICIE,
        "savefig.facecolor": SUPERFICIE,
        "axes.edgecolor": REJILLA,
        "axes.labelcolor": TEXTO_SUAVE,
        "axes.titlecolor": TEXTO,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": REJILLA,
        "grid.linewidth": 0.8,
        "xtick.color": TEXTO_SUAVE,
        "ytick.color": TEXTO_SUAVE,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "legend.labelcolor": TEXTO,
        "lines.linewidth": 2.0,
        "lines.markersize": 5,
        "font.family": "DejaVu Sans",
    })
