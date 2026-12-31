"""Draw the invented volatility skew example used in notes/03b. No market data is used."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

STRIKES = [65, 75, 85]
SHAPES = {"Put skew: a fall is feared more": ([40, 35, 32], "#257de0"),
          "Call skew: a spike is feared more": ([32, 35, 42], "#f47230"),
          "No skew": ([35, 35, 35], "#8a8a8a")}

fig, ax = plt.subplots(figsize=(8, 4.2))
for name, (vols, color) in SHAPES.items():
    ax.plot(STRIKES, vols, color=color, lw=2, marker="o", ms=7, mec="white", mew=1.5, ls="--" if name == "No skew" else "-")
    ax.annotate(f"{name} ({vols[-1]}%)", (85, vols[-1]), xytext=(10, 0), textcoords="offset points", va="center", fontsize=9,
                    bbox=dict(fc="white", ec="none", pad=1.5))
    if name != "No skew":
        ax.annotate(f"{vols[0]}%", (65, vols[0]), xytext=(-8, 0), textcoords="offset points", ha="right", va="center", fontsize=9,
                    bbox=dict(fc="white", ec="none", pad=1.5))
ax.set(xticks=STRIKES, xticklabels=["$65 strike\n(crash protection)", "$75 strike\n(today's price)", "$85 strike\n(spike protection)"],
       xlim=(62, 101), ylim=(29, 45), ylabel="Implied volatility, %")
ax.set_title("Same crude future, same expiry, different strikes (invented numbers)", loc="left", fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=0.8), ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(Path(__file__).resolve().parent.parent / "figures" / "skew_example.png", dpi=160)
