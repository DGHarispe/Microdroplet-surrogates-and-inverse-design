import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import matplotlib.cm as cm

from matplotlib.lines import Line2D


improve_visuals = False		#makes unanimous samples less visible.

df_syn = pd.read_csv("../../Datasets/S1/synthetic_cases_1.txt", sep="\t")
df_out = pd.read_csv("../../Datasets/S1/models_output_bothG.txt", sep="\t")

df = pd.merge(df_syn, df_out, on="Case")

feature_cols = [col for col in df_syn.columns if col != "Case"]
X = df[feature_cols].values

# Standardize
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# PCA (3D)
pca = PCA(n_components=3)
X_pca = pca.fit_transform(X_scaled)

print("Explained variance ratio:", pca.explained_variance_ratio_)
print("Total variance captured:", np.sum(pca.explained_variance_ratio_))

#########################
# Color + intensity mapping

intensity = (df["Max_Votes"].values - 10) / (20 - 10)

colormaps = {
    0: cm.Blues,
    1: cm.Greens,
    2: cm.Reds
}

# Condition: only color if Max_Votes < 8
mask = df["Max_Votes"].values < 20

# Default color (e.g., light gray, semi-transparent)
default_color = (0.7, 0.7, 0.7, 0.1)

if improve_visuals:
    # Nonlinear contrast
    gamma = 0.1
    intensity = intensity ** gamma
    colors = np.array([
        colormaps[cls](inten) if m else default_color
        for cls, inten, m in zip(df["Consensus_Class"], intensity, mask)
    ])
else:
    gamma = 2.0
    intensity = intensity ** gamma
    colors = np.array([
        colormaps[cls](inten) for cls, inten in zip(df["Consensus_Class"], intensity)
    ])

######################

# Encode intensity in size
#sizes = 10 + 40 * intensity
sizes = np.where(mask, 10 + 40 * intensity, 8)

# Plot (3D)
fig = plt.figure(figsize=(7, 6))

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

ax = fig.add_subplot(111, projection="3d")

ax.scatter(
    X_pca[:, 0],
    X_pca[:, 1],
    X_pca[:, 2],
    c=colors,
    s=sizes,
    depthshade=False
)

legend_elements = [
    Line2D([0], [0], marker='o', color='w', label='Dripping Regime',
           markerfacecolor=cm.Blues(0.8), markersize=8),
    Line2D([0], [0], marker='o', color='w', label='Widening Jet Regime',
           markerfacecolor=cm.Greens(0.8), markersize=8),
    Line2D([0], [0], marker='o', color='w', label='Narrowing Jet Regime',
           markerfacecolor=cm.Reds(0.8), markersize=8),
]

ax.legend(handles=legend_elements, title="Consensus Class",
    fontsize=12,
    title_fontsize=13)

ax.set_xlabel("PC1")
ax.set_ylabel("PC2")
ax.set_zlabel("PC3")
ax.set_title("PCA (3D) - Consensus Class + Confidence", fontsize=16)

plt.tight_layout()
plt.show()