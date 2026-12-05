import pandas as pd
import numpy as np
import matplotlib.colors as mcolors

import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, LogFormatterMathtext, ScalarFormatter
from matplotlib.ticker import FuncFormatter


NN_group = "bothG"

# CONFIG
use_cv = True
metric_threshold = 20

#file1 = "synthetic_cases_isoD_2v_n2.txt"
file1 = "../../Datasets/SH5/synthetic_cases_isoD_2v_n3.txt"
#file2 = "models_output_"+NN_group+"_isoD_2v_n2.txt"
file2 = "../../Datasets/SH5/second_eval/models_output_bothG_isoD_2v_n3.txt"

df1 = pd.read_csv(file1, sep="\t")
df2 = pd.read_csv(file2, sep="\t")

print(f"Std min: {df2["Std"].min()} - Std max: {df2["Std"].max()}")

print(f"Mean min: {df2["Mean"].min()} - Mean max: {df2["Mean"].max()}")

if use_cv:
    metric_series = 100 * df2["Std"] / (df2["Mean"] + 1e-20)
    metric_name = r"$c_v$"
else:
    metric_series = df2["Std"]
    metric_name = "Std"

#vmin, vmax = metric_series.min(), metric_series.max()
vmin, vmax = metric_threshold, metric_series.max()

#vmax = 0.52

metric_map = dict(zip(df2["Case"], metric_series))
df1["Uncertainty"] = df1["Case"].map(metric_map)

df1_sub = df1.copy()
uncertainty_sub = df1_sub["Uncertainty"]

# FILTER HIGH UNCERTAINTY
mask = uncertainty_sub > metric_threshold

x = df1_sub["C_out"].astype(float).values
y = df1_sub["W_in"].astype(float).values
c = uncertainty_sub.values

# colormap
cmap = mcolors.LinearSegmentedColormap.from_list("blue_yellow", ["darkslateblue", "yellow"])
norm = mcolors.Normalize(vmin=vmin, vmax=vmax)

plt.figure(figsize=(8, 5))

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

print(f"Total plotted points: {len(x[mask])}")

sc = plt.scatter(
    x[mask],
    y[mask],
    c=c[mask],
    cmap=cmap,
    norm=norm,
    edgecolors='black',
    linewidths=0.05,
    s=10
)

plt.xlabel(r"$\mathscr{C}a_{out}$")
plt.ylabel(r"$\mathscr{W}_{in}$")

plt.xscale("log")
plt.yscale("log")

#plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0,)))
#plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())
#plt.gca().xaxis.set_major_formatter(LogFormatterMathtext())

plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0, 2.0, 5.0)))
plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())
plt.gca().xaxis.set_major_formatter(ScalarFormatter())

#plt.title(f"Pre Enrichment - High-uncertainty Region ({metric_name} $>$ {metric_threshold} \%)", fontsize=16)

plt.plot([0.0004, 0.298], [1.8013, 1.8013], color='black', linestyle='-', linewidth=4, label='Line 1')
plt.plot([0.298, 0.44], [1.8013, 0.0005], color='black', linestyle='-', linewidth=4, label='Line 2')

x_min, y_min = 0.047, 0.035
x_max, y_max = 0.80, 20.0
plt.xlim(x_min, x_max)
plt.ylim(y_min, y_max)

cbar = plt.colorbar(sc)
cbar.set_label(metric_name, size=17)

cbar.formatter = FuncFormatter(lambda x, pos: f"{x:.0f}%")
cbar.update_ticks()

plt.tight_layout()
plt.show()