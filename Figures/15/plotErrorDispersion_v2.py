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

# ==========================================
# 1. Settings
# ==========================================
use_cv = False  # True: color by CV; False: color by tanh-compressed Delta

# Color-curve tuning (used when use_cv = False)
k = 1.7         # steepness at the origin (bigger = sharper, smaller = softer)
pct = 85        # percentile of |Delta| that sits near saturation

# ==========================================
# 2. Load error data (no header)
# ==========================================
data = np.loadtxt(
    "errorDiffsTotal.txt",
    delimiter="\t",
    converters=lambda x: x.replace(",", ".")
)

# First column = case number
case_number = data[:, 0].astype(int)

# Second and third columns = DiffPre and DiffPost
col1 = data[:, 1]
col2 = data[:, 2]

# Difference: DiffPost - DiffPre
diff = col2 - col1

# ==========================================
# 3. Optional CV calculation and matching
# ==========================================
if use_cv:
    # Change filename and separator as needed
    df2 = pd.read_csv("toCVs_drippingsGD_newE.txt", sep="\t", decimal=".")

    # Calculate CV
    df2["CV"] = 100 * df2["Std"] / (df2["Mean"] + 1e-20)

    # Match case numbers between files
    # Change "Case" to the actual case-number column name
    df2["Case"] = df2["Case"].astype(int)

    cv_map = df2.set_index("Case")["CV"]
    cv = pd.Series(case_number).map(cv_map).to_numpy()

    if np.isnan(cv).any():
        missing = case_number[np.isnan(cv)]
        print("Warning: CV not found for cases:", missing)

    # Exclude cases without a matched CV
    valid = np.isfinite(cv)
    x = col1[valid]
    y = diff[valid]
    cv = cv[valid]

else:
    # No CV needed; use all observations
    x = col1
    y = diff

    # tanh compression of Delta -> z in (-1, 1)
    vscale = np.percentile(np.abs(y), pct)
    if vscale == 0:
        vscale = 1.0
    z = np.tanh(k * y / vscale)

# ==========================================
# 4. Scatter plot
# ==========================================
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
    cbar.set_label(r"$c_v$", size=17)  # (\%)$", size=17)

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
    #cbar = plt.colorbar(scatter, extend="both", fraction=0.05, pad=0.02)
    #cbar.set_label(r"$\Delta$", size=17)

    # Place ticks at meaningful Delta values (colorbar lives in z-space)
    delta_ticks = np.array([-10, -5, -3, -2, -1, 0, 1, 2, 3, 5, 10])
    z_ticks = np.tanh(k * delta_ticks / vscale)

    #cbar.set_ticks(z_ticks)
    #cbar.set_ticklabels([f"{d:.3g}" for d in delta_ticks])


#plt.tick_params(axis='x', top=True, labeltop=True, bottom=False, labelbottom=False)
#plt.tick_params(axis='y', right=True, labelright=True, left=False, labelleft=False)
#plt.gca().xaxis.set_label_position('top')
#plt.gca().yaxis.set_label_position('right')


# ==========================================
# 5. Reference lines
# ==========================================
x_min = min(x.min(), 0)
x_max = max(x.max(), 0)
x_line = np.linspace(x_min, x_max, 200)

# Horizontal line y = 0
plt.axhline(
    y=0,
    color="red",
    linestyle="--",
    linewidth=2.5,
    label=r"$\Delta$ = 0"
)

# Reference line y = -x
plt.plot(
    x_line, -x_line,
    color="mediumblue",
    linestyle="-",
    linewidth=2.5,
    label=r"$\Delta$ = -$|\varepsilon_{d}^{1}|$"
)

# ==========================================
# 6. Labels and formatting
# ==========================================
# plt.xlabel("|Epsilon 1|")
plt.xlabel(r"$|\varepsilon_{d}^{1}|$")
# plt.ylabel("|Epsilon 2| - |Epsilon 1|")
plt.ylabel(r"$\Delta$")
# plt.title(r"Difference vs $|\varepsilon_{d}^{1}|$")

plt.yticks(np.linspace(-30,10, 3))

plt.legend( loc="lower left", fontsize=14 )
plt.grid(alpha=0.25)

#plt.xlim(-1,32)
#plt.ylim(-32, 10)

plt.rcParams['xtick.top'] = plt.rcParams['xtick.labeltop'] = True
plt.rcParams['xtick.bottom'] = plt.rcParams['xtick.labelbottom'] = False

plt.tight_layout()
plt.show()