"""Directly labeled portfolio charts."""
import matplotlib.pyplot as plt
import numpy as np

INK, TEAL = "#19354B", "#00796B"


def bars(labels, values, title, subtitle, file, signed=False):
    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=160)
    fig.subplots_adjust(left=.27, right=.96, top=.72, bottom=.06)
    fig.text(.035, .86, title, color=INK, fontsize=16, weight="bold")
    fig.text(.035, .766, subtitle, color="#466079", fontsize=10.5)
    colors = [TEAL if v >= 0 else "#A44A2B" for v in values] if signed else [
        TEAL if label == "Random Forest" else "#93B0C2" for label in labels]
    ax.barh(labels, values, height=.58, color=colors)
    ax.invert_yaxis()
    scale = max(abs(v) for v in values)
    ax.set_xlim(min(values)-.25*scale if signed else 0, scale*1.28)
    ax.axvline(0, color="#AABDC8", lw=1)
    ax.spines[:].set_visible(False)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=10, colors=INK, labelsize=10.5)
    for i, v in enumerate(values):
        ax.text(v + (.02 if v >= 0 else -.02)*scale, i,
                f"{v:+.1f} pp" if signed else f"{v:,.0f}", va="center",
                ha="left" if v >= 0 else "right", color=INK, weight="bold", fontsize=11)
    fig.savefig(file)
    plt.close(fig)


def targeting(results, test):
    labels = ["Random selection", "Longest gap", "Logistic regression", "Random Forest", "XGBoost"]
    bars(labels, [1000*test.inactive.mean(), *results.loc[labels[1:], "found"]],
         "Who went inactive among 1,000 selected cardholders?",
         "August test  •  Higher counts mean better targeting. Random selection is an expected count.",
         "targeting.png")


def drivers(effects):
    ranked = effects.sort_values(key=np.abs, ascending=False)
    bars(ranked.index, ranked.values*100, "What changed one customer’s risk score?",
         "SHAP contributions in percentage points (pp)  •  Positive values raise the estimated risk.",
         "drivers.png", True)
