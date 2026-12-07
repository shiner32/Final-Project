import json
from os import path, times
import re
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


def plot_line_against_dependent_variable(times: dict[str, dict[int, float]], title: str, xlabel: str, ylabel: str, filename: str):
    
    fig, ax = plt.subplots(figsize=(8, 8))
    for solver, d in times.items():
        ns = sorted(d)
        ax.plot(ns, [d[n] for n in ns], marker="o", linewidth=2, label=solver)

    if title != "SAT Total Time":
         ax.set_yscale("log")    
    ax.set_title(title, fontsize=16)
    ax.set_xlabel(xlabel, fontsize=16)
    ax.set_ylabel(ylabel, fontsize=16)
    ax.set_xticks(sorted({n for d in times.values() for n in d}))
    ax.tick_params(axis="both", labelsize=14)
    ax.legend(fontsize=14)

    plt.tight_layout()
    plt.savefig(f"./figs/{filename}", dpi=150)
    plt.show()




#Usage:

with open("./data/node_counts.json", "r", encoding="utf-8") as f:
        data = json.load(f)
nodes_expanded = {}
for key, value in data.items():
    m = re.fullmatch(r"(.+)_(\d+)", key)
    if m:
        solver, n = m.group(1), int(m.group(2))
        nodes_expanded.setdefault(solver, {})[n] = value

plot_line_against_dependent_variable(nodes_expanded, "Nodes Expanded", "Board size n", "Number of nodes expanded", "nodes_expanded_plot.png")


with open("./data/sat_total_solutions.json", "r", encoding="utf-8") as f:
        data = json.load(f)
times = {}
for key, value in data.items():
    m = re.fullmatch(r"(.+)_total_time_(\d+)", key)
    if m:
        solver, n = m.group(1), int(m.group(2))
        times.setdefault(solver, {})[n] = value
plot_line_against_dependent_variable(times, "SAT Total Time", "Board size n", "Time to find all solutions (s)", "sat_total_time_plot.png")



