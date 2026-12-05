import matplotlib.pyplot as plt
import os

def largest_size_plot(d):
    # sort in decreasing order
    d = dict(sorted(d.items(), key=lambda item: item[1], reverse=True))
    fig, ax = plt.subplots(figsize=(8, 8))
    bars = ax.bar(d.keys(), d.values())
    ax.bar_label(bars, fontsize=14, padding=3)   # small gap between bar and label
    ax.tick_params("x", rotation=45, rotation_mode="xtick")

    ax.set_ylabel("Largest problem size solved", fontsize=16)
    ax.margins(y=0.15)   # extra space above the tallest bar
    ax.tick_params(axis="both", labelsize=14)
    ax.tick_params("x", rotation=45, rotation_mode="xtick")

    plt.tight_layout()

    os.makedirs("./figs", exist_ok=True)
    plt.savefig("./figs/largest_size_plot.png", dpi=150)
    plt.show()
