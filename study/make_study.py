"""Build the exposure study charts and numbers. Run: python study/make_study.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cbam_ready.cost import CostInputs, certificate_cost  # noqa: E402
from cbam_ready.emissions import specific_embedded_emissions  # noqa: E402
from cbam_ready.factors import CBAM_FACTOR  # noqa: E402
from cbam_ready.profiles import ALL  # noqa: E402

OUT = Path(__file__).resolve().parent
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = ["#a9cdf4", "#5c9ee8", "#1b5fae"]  # one hue, light to dark = low to high carbon price
PRICES = [60, 80, 100]
EU_STEEL_EXPORT_MT = 4.03  # finished steel exported to the EU, FY24 (Down To Earth)

rows = {}
for name, f in ALL.items():
    see = specific_embedded_emissions(f()).see_counted
    rows[name] = {"see": round(see, 2), **{f"eur_per_t_at_{p}": round(certificate_cost(CostInputs(1, see, p, year=2034)).cost_per_tonne_eur, 1) for p in PRICES}}

fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
names = list(rows)
w = 0.26
for i, p in enumerate(PRICES):
    xs = [j + (i - 1) * (w + 0.02) for j in range(len(names))]
    vals = [rows[n][f"eur_per_t_at_{p}"] for n in names]
    ax.bar(xs, vals, width=w, color=SEQ[i], label=f"EU carbon price €{p}/t")
    for x, v in zip(xs, vals):
        ax.text(x, v + 3, f"€{v:.0f}", ha="center", fontsize=8, color=TXT)
ax.set_xticks(range(len(names))); ax.set_xticklabels([f"{n}\n({rows[n]['see']} tCO2/t)" for n in names], fontsize=9)
ax.set_ylabel("€ per tonne exported", color=TXT2)
ax.spines[["top", "right"]].set_visible(False); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("CBAM cost per tonne once EU free allocation ends (2034)", loc="left", fontweight="bold", fontsize=13)
ax.legend(frameon=False, fontsize=9)
fig.text(0.01, 0.01, "Illustrative installation profiles, not real plants. Direct emissions only, as CBAM counts for steel and aluminium. No India carbon-price deduction.",
         fontsize=7.5, color=TXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT / "cost_per_tonne_2034.png", facecolor="white"); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
yrs = list(CBAM_FACTOR); removed = [round((1 - CBAM_FACTOR[y]) * 100, 1) for y in yrs]
ax.plot(yrs, removed, color="#257de0", lw=2, marker="o", ms=5)
for y, v in zip(yrs, removed):
    ax.text(y, v + 4, f"{v:g}%", ha="center", fontsize=8, color=TXT)
ax.set_ylim(0, 112); ax.set_ylabel("% of EU free allocation removed", color=TXT2)
ax.spines[["top", "right"]].set_visible(False); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_title("How fast CBAM bites: free allocation phase-out", loc="left", fontweight="bold", fontsize=12)
fig.tight_layout(); fig.savefig(OUT / "phase_out.png", facecolor="white"); plt.close(fig)

exposure = {n: {p: round(rows[n][f"eur_per_t_at_{p}"] * EU_STEEL_EXPORT_MT, 0) for p in PRICES}
            for n in names if "aluminium" not in n.lower()}
(OUT / "study_numbers.json").write_text(json.dumps({"per_route": rows, "eur_million_if_all_4.03Mt_on_route": exposure}, indent=2))
print(json.dumps({"per_route": rows, "exposure_eur_m": exposure}, indent=2))
