import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams.update({
    'axes.labelsize': 15,
    'xtick.labelsize': 16,
    'ytick.labelsize': 16,
    'font.size': 10,
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage[mathscr]{euscript}"
})

use_cv = False  # True: color by CV; False: color by tanh-compressed Delta

# Color-curve tuning (used when use_cv = False)
k = 1.7         # steepness at the origin (bigger = sharper, smaller = softer)
pct = 85        # percentile of |Delta| that sits near saturation

# Load file with header and comma decimals
df = pd.read_csv(
    "cases_sim_vs_preds.txt",
    sep="\t",
    decimal=","
)

# Last three columns: sim_diam, pred_ed1, pred_ed2
sim_diam = df.iloc[:, 3].to_numpy(dtype=float)
pred_ed1 = df.iloc[:, 4].to_numpy(dtype=float)
pred_ed2 = df.iloc[:, 5].to_numpy(dtype=float)

# Compute DiffPre and DiffPost
diffpre = np.abs(100.0 - pred_ed1 * 100.0 / sim_diam)
diffpost = np.abs(100.0 - pred_ed2 * 100.0 / sim_diam)

# Difference: DiffPost - DiffPre
diff = diffpost - diffpre

x = diffpre
y = diff

# tanh compression of Delta -> z in (-1, 1)
vscale = np.percentile(np.abs(y), pct)
if vscale == 0:
    vscale = 1.0
z = np.tanh(k * y / vscale)

plt.figure(figsize=(4, 3))

if use_cv:
    scatter = plt.scatter(
        x, y,
        c=cv,
        cmap="viridis",
        alpha=0.85,
        edgecolors="black",
        linewidths=0.3
    )
    cbar = plt.colorbar(scatter)
    cbar.set_label(r"$c_v$", size=17)

else:
    scatter = plt.scatter(
        x, y, s=20,
        c=z,
        cmap="RdYlGn_r",  # <0 -> green, 0 -> yellow, >0 -> red
        vmin=-1,
        vmax=1,
        alpha=0.85,
        edgecolors="black",
        linewidths=0.2
    )
    # Place ticks at meaningful Delta values (colorbar lives in z-space)
    delta_ticks = np.array([-10, -5, -3, -2, -1, 0, 1, 2, 3, 5, 10])
    z_ticks = np.tanh(k * delta_ticks / vscale)

x_min = min(x.min(), 0)
x_max = max(x.max(), 0)
x_line = np.linspace(x_min, x_max, 200)

plt.axhline(
    y=0,
    color="red",
    linestyle="--",
    linewidth=2.5,
    label=r"$\Delta$ = 0"
)

plt.plot(
    x_line, -x_line,
    color="mediumblue",
    linestyle="-",
    linewidth=2.5,
    label=r"$\Delta$ = -$|\varepsilon_{d}^{1}|$"
)

plt.xlabel(r"$|\varepsilon_{d}^{1}|$")
plt.ylabel(r"$\Delta$")
plt.yticks(np.linspace(-30, 10, 3))

plt.legend(loc="lower left", fontsize=14)
plt.grid(alpha=0.25)

plt.rcParams['xtick.top'] = plt.rcParams['xtick.labeltop'] = True
plt.rcParams['xtick.bottom'] = plt.rcParams['xtick.labelbottom'] = False

plt.tight_layout()
plt.show()
