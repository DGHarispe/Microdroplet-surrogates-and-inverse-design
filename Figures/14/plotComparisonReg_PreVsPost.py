import pandas as pd
import numpy as np
import matplotlib.colors as mcolors

import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, LogFormatterMathtext
from matplotlib.ticker import FuncFormatter

# Set the columns to plot
x_col = 'C_out'
y_col = 'W_in'
status_col = 'Status'

files = ['comparisonReg_PreVsPost.txt']

# Status -> (color, label)
# NOTE: your mapping listed 2 twice; assuming -2 = bad
status_map = {
     2: ('#1a9850', 'Fixed'),
     1: ('#a6d96a', 'Unaffected'),
    -1: ('#fdae61', 'Unfixed'),
    -2: ('#d73027', 'Degraded'),
}

# Plot
plt.figure(figsize=(10, 6))

plt.rcParams.update({
    'axes.labelsize': 15,
    'xtick.labelsize': 14,
    'ytick.labelsize': 14,
    'font.size': 10,
	"text.usetex": True,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times"],
    "text.latex.preamble": (
        r"\usepackage{mathptmx}"
        r"\usepackage{amsmath}"
        r"\usepackage{amssymb}"
        r"\usepackage[mathscr]{euscript}"
    )
})

for dataFile in files:
    # Read data from file
    try:
        with open(dataFile, 'r') as f:
            lines = [line.strip().split() for line in f if line.strip()]
    except Exception as e:
        print(f"Could not read {dataFile}: {e}")
        break

    headers = lines[0]
    data = lines[1:]

    # Get column indexes
    try:
        x_idx = headers.index(x_col)
        y_idx = headers.index(y_col)
        s_idx = headers.index(status_col)
    except ValueError as e:
        print(f"Column not found: {e}")
        exit(1)

    # Group points by status
    groups = {s: {'x': [], 'y': []} for s in status_map}

    for row in data:
        if len(row) <= max(x_idx, y_idx, s_idx):
            continue
        try:
            x_val = float(row[x_idx])
            y_val = float(row[y_idx])
            status = int(float(row[s_idx]))  # tolerate "2.0" style
            if x_val > 0 and y_val > 0 and status in groups:
                groups[status]['x'].append(x_val)
                groups[status]['y'].append(y_val)
        except ValueError:
            continue

    # Plot each status group with its own color/label
    for status, (color, label) in status_map.items():
        xs = groups[status]['x']
        ys = groups[status]['y']
        if xs:
            plt.scatter(xs, ys, color=color, marker='o', s=60,
                        edgecolors='black', linewidths=0.4, label=label)

# Axis and formatting

plt.xscale("log")
plt.yscale("log")


plt.title("Results for regime prediction with retrained ensemble", fontsize=16)
plt.xlabel(r"$\mathscr{C}a_{out}$")
plt.ylabel(r"$\mathscr{W}_{in}$")

plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0,)))

# 2. Hide the minor sub-tick text labels entirely
plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())

# 3. Apply the standard mathtext formatter
plt.gca().xaxis.set_major_formatter(LogFormatterMathtext())

plt.grid(True, which='both', linestyle='--', linewidth=0.5)

plt.plot([0.0004, 0.298], [1.8013, 1.8013], color='black', linestyle='-', linewidth=4)
plt.plot([0.298, 0.44], [1.8013, 0.0005], color='black', linestyle='-', linewidth=4)

x_min, y_min = 0.047, 0.035
x_max, y_max = 0.80, 20.0
plt.xlim(x_min, x_max)
plt.ylim(y_min, y_max)

plt.tight_layout()
plt.legend(title="Status", loc="upper right",
    fontsize=12,
    title_fontsize=12)
plt.show()