import matplotlib.pyplot as plt
import os

def largest_size_plot(d, title="largest_size_plot"):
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
    plt.savefig(f"./figs/{title}.png", dpi=150)
    plt.show()

def runtime_plot(d, title="runtime_plot"):
    fig, ax = plt.subplots(figsize=(8, 8))
    for label, data in d.items():
        ns, ts = zip(*data) # unpack data
        ax.plot(ns, ts, marker="o", markersize=5)
    ax.set_xlabel("Problem size", fontsize=16)
    ax.set_ylabel("Time (sec)", fontsize=16)
    ax.legend(d.keys(), fontsize=16)

    plt.tight_layout()
    os.makedirs("./figs", exist_ok=True)
    plt.savefig(f"./figs/{title}.png", dpi=150)
    plt.show()

def paired_size_plot(d_new, d_base, new_label="C++", base_label="Python",
                     title="largest_size_paired"):
    # sort algorithms by the new (faster) version, decreasing
    algs = sorted(d_new, key=d_new.get, reverse=True)
    new_vals = [d_new[a] for a in algs]
    base_vals = [d_base[a] for a in algs]

    x = list(range(len(algs)))
    width = 0.38

    fig, ax = plt.subplots(figsize=(8, 8))
    b1 = ax.bar([i - width/2 for i in x], base_vals, width, label=base_label, color="tab:gray")
    b2 = ax.bar([i + width/2 for i in x], new_vals, width, label=new_label, color="tab:blue")

    ax.bar_label(b1, fontsize=14, padding=3)
    ax.bar_label(b2, fontsize=14, padding=3)

    ax.set_xticks(x, algs)
    ax.set_ylabel("Largest problem size solved", fontsize=16)
    ax.margins(y=0.15)
    ax.tick_params(axis="both", labelsize=14)
    ax.legend(fontsize=16)

    plt.tight_layout()
    os.makedirs("./figs", exist_ok=True)
    plt.savefig(f"./figs/{title}.png", dpi=150)
    plt.show()


def plot_lines(d, title, xlabel, ylabel, filename, log_y=False):
    fig, ax = plt.subplots(figsize=(8, 8))
    for label, data in d.items():
        ns, ys = zip(*sorted(data.items())) # unpack data
        ax.plot(ns, ys, marker="o", markersize=5)
    if log_y:
        ax.set_yscale("log")
    ax.set_title(title, fontsize=16)
    ax.set_xlabel(xlabel, fontsize=16)
    ax.set_ylabel(ylabel, fontsize=16)
    ax.set_xticks(sorted(set().union(*d.values())))
    ax.legend(d.keys(), fontsize=16)

    plt.tight_layout()
    os.makedirs("./figs", exist_ok=True)
    plt.savefig(f"./figs/{filename}", dpi=150)
    plt.show()
