"""Render numbered report equations as transparent PNG images sized to match 12pt body text."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent.parent / "Diagrams"
OUT.mkdir(parents=True, exist_ok=True)

EQUATIONS = {
    1: r"$\bar{y}_{t,w} = \frac{1}{w}\sum_{j=1}^{w} y_{t-j}$",
    2: r"$\mathrm{MAE} = \frac{1}{n}\sum_{i=1}^{n}\left|y_i-\hat{y}_i\right|$",
    3: r"$\mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}\left(y_i-\hat{y}_i\right)^2}$",
    4: r"$\mathrm{MAPE} = \frac{100}{n}\sum_{i=1}^{n}\left|\frac{y_i-\hat{y}_i}{\max(y_i,1)}\right|$",
    5: r"$D_L = \sum_{t=1}^{L}\hat{y}_t$",
    6: r"$SS = z\,\sigma_e\sqrt{L}$",
    7: r"$ROP = D_L + SS$",
    8: r"$IP = OH + OO - C$",
    9: r"$EOQ = \sqrt{\frac{2DS}{H}}$",
}


def main():
    plt.rcParams["mathtext.fontset"] = "stix"
    for number, latex in EQUATIONS.items():
        fig = plt.figure(figsize=(6.0, 1.0), dpi=300)
        fig.patch.set_alpha(0)
        fig.text(0.5, 0.5, latex, ha="center", va="center", fontsize=12.5, color="#101828")
        fig.savefig(OUT / f"eq_{number}.png", dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.04)
        plt.close(fig)
    print("equations written to", OUT)


if __name__ == "__main__":
    main()
