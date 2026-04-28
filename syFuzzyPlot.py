"""================================================================

syFuzzyPlot.py

Complementary to syFuzzy.py
High‑quality fuzzy variable plotting using Matplotlib

  Raul E. Sánchez-Yánez
  Universidad de Guanajuato, DICIS

Port from C++ code
Ver 2026-04-17, SanchezY

================================================================"""

import numpy as np
import matplotlib.pyplot as plt
from syFuzzy import fuzzySET, fuzzyVAR, TRIANGULAR, TRAPEZOIDAL, GAUSSIANX


# ================================================================
# Plot a single fuzzy SET
# ================================================================
def plot_fuzzy_set(fzSet, low=None, high=None, resolution=400, ax=None):

    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 3))

    if low is None:
        low = fzSet.par[0]
    if high is None:
        high = fzSet.par[3]

    x = np.linspace(low, high, resolution)
    y = np.array([fzSet.membership(v) for v in x])

    ax.plot(x, y, linewidth=2, color="blue")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(f"Fuzzy Set: {fzSet.label}")
    ax.grid(True, alpha=0.3)
    ax.set_xlabel("Universe of Discourse")
    ax.set_ylabel("Membership")

    return ax


# ================================================================
# Plot entire fuzzy VARIABLE
# ================================================================
def plot_fuzzy_var(fzVar, resolution=400, figsize=(10, 4), colors=None):

    if colors is None:
        # color palette
        colors = [
            "#D95319", "#EDB120", "#77AC30", "#4DBEEE", "#0072BD", "#A2142F", "#7E2F8E" ]

    fig, ax = plt.subplots(figsize=figsize)

    low = fzVar.lowLimit
    high = fzVar.upLimit

    x = np.linspace(low, high, resolution)

    # plot each set
    for i, fs in enumerate(fzVar.fuzSet):
        y = np.array([fs.membership(v) for v in x])
        ax.plot(x, y, linewidth=2, color=colors[i % len(colors)], label=fs.label)

        # peak label
        cx = fs.par[1]
        cy = fs.membership(cx)
        ax.text(cx, cy + 0.05, fs.label, fontsize=9,
                ha='center', color=colors[i % len(colors)])

    ax.set_ylim(-0.05, 1.05)
    ax.set_xlim(low, high)
    ax.set_title(f"Linguistic Variable: {fzVar.label}")
    ax.set_xlabel(f"{fzVar.label} [{fzVar.units}]")
    ax.set_ylabel("Membership")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")

    return fig, ax


# ================================================================
# Plot fuzzy variable + vertical line at given value
# ================================================================
def plot_fuzzy_var_value(fzVar, value, resolution=400, figsize=(10,4), color="magenta"):

    fig, ax = plot_fuzzy_var(fzVar, resolution=resolution, figsize=figsize)

    # vertical line
    ax.axvline(value, color=color, linestyle="--", linewidth=2)
    ax.text(value, 1.02, f"value={value}", color=color, ha="center")

    return fig, ax


# ================================================================
# TEST
# ================================================================
def syFuzzyPlot_TEST():
    Height = fuzzyVAR("HEIGHT", 100, 220, 4, "cm")
    Height.fuzSet[0].label = "LOW"
    Height.fuzSet[1].label = "MEDIUM"
    Height.fuzSet[2].label = "HIGH"
    Height.fuzSet[3].label = "GIANT"

    # Plot variable
    plot_fuzzy_var(Height)
    plt.show()

    # Plot with a test value
    plot_fuzzy_var_value(Height, value=185)
    plt.show()
    
# Run test if executed directly
if __name__ == "__main__":
    syFuzzyPlot_TEST()