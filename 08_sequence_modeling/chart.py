import json
from pathlib import Path
import matplotlib.pyplot as plt


def draw(results):
    names = ["Last event", "Transformer", "GRU", "XGBoost"]
    scores = [results[name]["correct"]/30 for name in names]
    fig, ax = plt.subplots(figsize=(9, 3.45), dpi=160)
    fig.subplots_adjust(left=.19, right=.94, bottom=.05, top=.70)
    fig.text(.035, .84, "The three trained models finished within one percentage point",
             fontsize=14, weight="bold", color="#16344a")
    fig.text(.035, .74, "Share of next events predicted correctly  •  3,000 simulated customers held out for testing",
             fontsize=10.5, color="#425b70")
    ax.barh(names, scores, height=.57, color=["#a9bcca", "#597c97", "#597c97", "#00796b"])
    ax.invert_yaxis()
    ax.set_xlim(0, 44)
    ax.tick_params(length=0, pad=10, labelsize=11, colors="#16344a")
    ax.set_xticks([])
    ax.spines[:].set_visible(False)
    for i, score in enumerate(scores):
        ax.text(score+.6, i, f"{score:.1f}%", color="#16344a", weight="bold", va="center")
    fig.savefig("accuracy.png")
    plt.close(fig)


if __name__ == "__main__":
    draw(json.loads(Path("results.json").read_text()))
