"""Directly labeled chart for the sequence-modeling case study."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

INK, TEAL, GREY = "#19354B", "#00796B", "#93B0C2"
HERE = Path(__file__).parent


def accuracy_chart(results_file=HERE / "results.json", file=HERE / "accuracy.png"):
    results = json.loads(Path(results_file).read_text())
    rows = [
        ("Most frequent first task", results["Repeat rule"]["correct"]),
        ("GRU", results["GRU"]["correct"]),
        ("Transformer encoder", results["Transformer"]["correct"]),
        ("XGBoost with first-task counts", results["XGBoost with session counts"]["correct"]),
        ("XGBoost without them", results["XGBoost"]["correct"]),
    ]
    labels = [r[0] for r in rows]
    values = [r[1] / 30 for r in rows]  # 3,000 test customers -> percent
    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=160)
    fig.subplots_adjust(left=.30, right=.96, top=.72, bottom=.06)
    fig.text(.035, .86, "Networks matched a simple repeat rule", color=INK,
             fontsize=16, weight="bold")
    fig.text(.035, .766, "Share of next tasks predicted correctly · 3,000 simulated test customers",
             color="#466079", fontsize=10.5)
    colors = [TEAL if l in ("GRU", "Transformer encoder") else GREY for l in labels]
    ax.barh(labels, values, height=.58, color=colors)
    ax.invert_yaxis()
    ax.set_xlim(0, 90)
    ax.spines[:].set_visible(False)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=10, colors=INK, labelsize=10.5)
    for i, v in enumerate(values):
        ax.text(v + 1, i, f"{v:.1f}%", va="center", color=INK, weight="bold", fontsize=11)
    fig.savefig(file)
    plt.close(fig)


if __name__ == "__main__":
    accuracy_chart()
