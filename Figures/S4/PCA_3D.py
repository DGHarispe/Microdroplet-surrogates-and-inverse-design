import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import matplotlib.cm as cm

from matplotlib.ticker import FuncFormatter

NN_group = "bothG"

df_syn = pd.read_csv("../../Datasets/S2/synthetic_cases_v2_forPaper_noKNN.txt", sep="\t")

df_out = pd.read_csv(f"../../Datasets/S2/models_output_bothG_v2_forPaper_noKNN.txt", sep="\t")

use_cv = True          # True for CV (std/mean), False for Std
apply_threshold = False # Set to True to fade out low-uncertainty points
threshold_val = 10.0 #0.10    # Points below this Std or CV will be gray/transparent
#threshold_val = 1.4e-5

hide_below_threshold = False   # if True, points below threshold are not plotted
df = pd.merge(df_syn, df_out, on="Case")

feature_cols = [col for col in df_syn.columns if col != "Case"]
X = df[feature_cols].values

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
pca = PCA(n_components=3)
X_pca = pca.fit_transform(X_scaled)

if use_cv:
    plot_values = 100 * df["Std"].values / (df["Mean"].values + 1e-20)
    label_text = r"$c_v$ (\%)"
else:
    plot_values = df["Std"].values
    label_text = "Absolute Uncertainty (Std)"

v_min, v_max = plot_values.min(), plot_values.max()

intensity = (plot_values - v_min) / (v_max - v_min + 1e-15)
intensity = intensity ** 1.5

if apply_threshold:
    v_min = threshold_val

cmap = cm.magma
base_colors = cmap(intensity)

mask_low = plot_values < threshold_val
mask_high = ~mask_low

if apply_threshold:
    if hide_below_threshold:
        # HARD FILTER: remove low-confidence points entirely
        X_plot = X_pca[mask_high]
        colors_plot = base_colors[mask_high]
        sizes_plot = 10 + 60 * intensity[mask_high]
        linewidth_plot = 0.2
    else:
        # SOFT FILTER: fade low-confidence points
        X_plot = X_pca
        fade_color = np.array([0.7, 0.7, 0.7, 0.1])
        colors_plot = np.where(mask_low[:, None], fade_color, base_colors)
        sizes_plot = np.where(mask_low, 5, 10 + 60 * intensity)
        linewidth_plot = np.where(mask_low, 0, 0.2)
else:
    # NO FILTER: Plot all points normally with their full color mapping
    X_plot = X_pca
    colors_plot = base_colors
    sizes_plot = 10 + 60 * intensity
    linewidth_plot = 0.2

print(f"Total points plotted on screen: {len(X_plot)}")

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

fig = plt.figure(figsize=(8, 7))
ax = fig.add_subplot(111, projection="3d")


p = ax.scatter(
    X_plot[:, 0],
    X_plot[:, 1],
    X_plot[:, 2],
    c=colors_plot,
    s=sizes_plot,
    edgecolors='w',
    linewidth=linewidth_plot,
    depthshade=True
)

sm = plt.cm.ScalarMappable(
    cmap=cmap,
    norm=plt.Normalize(vmin=v_min, vmax=v_max)
)

cbar = fig.colorbar(sm, ax=ax, shrink=0.5, aspect=10, pad=0.07)
cbar.set_label(label_text, rotation=270, labelpad=15)

cbar.ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:.0f}%"))

ax.set_xlabel(f"PC1")
ax.set_ylabel(f"PC2")
ax.set_zlabel(f"PC3")

plt.tight_layout()

plt.savefig(
    "pca3D.png",
    dpi=300,
    bbox_inches="tight",
    pad_inches=0.01
)

plt.show()
