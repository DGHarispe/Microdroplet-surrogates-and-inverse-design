import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors


NN_group = "grupoA"

# -----------------------

#votes_tresh = 21	#samples with a number of consensus votes smaller than this will be shown
votes_tresh = 18

file1 = "../../Datasets/S1/synthetic_cases_1.txt"
#file2 = "models_output_"+NN_group+".txt"
file2 = "../../Datasets/S1/models_output_bothG.txt"

df1 = pd.read_csv(file1, sep="\t")
df2 = pd.read_csv(file2, sep="\t")

fraction_keep_10 = 0.05      #fraction of "completely sure"
base_color = np.array(mcolors.to_rgb("green"))

# ALIGN VOTES
votes_map = dict(zip(df2["Case"], df2["Max_Votes"]))
votes = df1["Case"].map(votes_map).fillna(4)

# EQUISPACED DOWNSAMPLING
mask_10 = (votes == 20)
indices_10 = np.where(mask_10)[0]

N = len(indices_10)
k = int(N * fraction_keep_10)

if k > 0:
    selected_positions = np.linspace(0, N - 1, k, dtype=int)
    keep_10 = indices_10[selected_positions]
else:
    keep_10 = np.array([], dtype=int)

final_mask = (~mask_10).copy()
final_mask.iloc[keep_10] = True

df1_sub = df1[final_mask]
votes_sub = votes[final_mask]

#def vote_to_color(v):
#    vmin, vmax = 4, 10
#    
#    # Normalize (0 → 1)
#    t = (v - vmin) / (vmax - vmin)
#    
#    # Apply gamma to enhance contrast
#    t = t ** 2.5
#    
#    blue = np.array(mcolors.to_rgb("green"))
#    red  = np.array(mcolors.to_rgb("red"))
#    
#    # Interpolate: 0 → red, 1 → blue
#    return (1 - t) * red + t * blue
#
#colors = np.array([vote_to_color(v) for v in votes_sub])

vmin, vmax = 10, 20

# Custom colormap: red → green
cmap = mcolors.LinearSegmentedColormap.from_list(
    "red_green", ["red", "green"]
)

norm = mcolors.Normalize(vmin=vmin, vmax=vmax)

#columns = [c for c in df1.columns if c != "Case"]
#n = len(columns)

plt.rcParams.update({
    'axes.labelsize': 15,
    'xtick.labelsize': 14,
    'ytick.labelsize': 14,
    'font.size': 10,
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage[mathscr]{euscript}"
})

# FIXED: Escaped text styles inside math mode to prevent LaTeX compilation errors
label_map = {
    "C_out": r"$\mathscr{C}a_{\mathrm{out}}$",
    "W_in": r"$\mathscr{W}_{\mathrm{in}}$",
    "mu_in": r"$\mu_{\mathrm{in}}$",
    "mu_out": r"$\mu_{\mathrm{out}}$",
    "radius_in": r"$\mathrm{radius}_{\mathrm{in}}$"
}

skip_columns = {"u_in", "u_out"}
original_columns = [c for c in df1.columns if c != "Case" and c not in skip_columns]

# Mapped labels for display
columns = [label_map.get(c, c) for c in original_columns]

n = len(original_columns)
fig, axes = plt.subplots(n, 1, figsize=(8, 2*n), sharex=False)


#Define range for other plots
#region_min = 0.08   # u_in
#region_max = 0.09   # u_in

#mu_in
region_min = 0.00
region_max = 0.00503

draw_region = True
# Mascaras:
region_variable = "mu_in"
mask_uin = (df1_sub[region_variable] >= region_min) & (df1_sub[region_variable] <= region_max) & (votes_sub < 8)
#mask_uin = (votes_sub < 8)
mask_votes = votes_sub < votes_tresh

# Ensure axes is iterable even if n=1
if n == 1:
    axes = [axes]

for ax, col_label, col_orig in zip(axes, columns, original_columns):
    values = df1_sub[col_orig].astype(float).values
    
    # small jitter to avoid overlap
    y = np.random.uniform(-0.01, 0.01, size=len(values))
    
    # baseline
    ax.hlines(0, values.min(), values.max(), linewidth=1)
    
    # scatter
    sc = ax.scatter(values[mask_votes], y[mask_votes],
                    c=votes_sub[mask_votes], cmap=cmap, norm=norm)
    
    # Set title using the mapped label
    ax.set_title(col_label, fontsize=20)
    ax.set_yticks([])

plt.tight_layout(pad=2.0)

fig.subplots_adjust(right=0.89)  # shrink main plot area
cbar_ax = fig.add_axes([0.90, 0.15, 0.02, 0.7])  # [left, bottom, width, height]
cbar = fig.colorbar(sc, cax=cbar_ax)
cbar.set_label("Max Votes")

plt.show()