import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors
from scipy.stats import gaussian_kde

# Define the suffixes to iterate over
suffixes = [
    "Cout",
    "Win",
    "muin",
    "muout",
    "radiusin"
]

# Map suffixes to LaTeX formatted strings
label_map = {
    "Cout": r"$\mathscr{C}a_{out}$",
    "Win": r"$\mathscr{W}_{in}$",
    "muin": r"$\mu_{\mathrm{in}}$",
    "muout": r"$\mu_{\mathrm{out}}$",
    "radiusin": r"$radius_{\mathrm{in}}$"
}

n = len(suffixes)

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

# --- INITIALIZE BOTH WINDOWS ---
fig1, axes1 = plt.subplots(n, 1, figsize=(8.5, 2.5*n), sharex=False)
#fig2, axes2 = plt.subplots(n, 1, figsize=(8, 2.5*n), sharex=False)

#fig1.suptitle("Density Plots (Isolated Parameters)", fontsize=14, y=0.98)
#fig2.suptitle("Probability Plots (Isolated Parameters)", fontsize=14, y=0.98)

# Ensure axes are iterable
if n == 1:
    axes1 = [axes1]
    axes2 = [axes2]

votes_tresh = 21
fraction_keep_10 = 1.      # fraction of "completely sure"
base_color = np.array(mcolors.to_rgb("green"))

# Loop through subplots and suffixes simultaneously
#for ax1, ax2, suffix in zip(axes1, axes2, suffixes):
for ax1, suffix in zip(axes1, suffixes):
    file1 = f"../../Datasets/SH1/synthetic_cases_isoD_{suffix}.txt"
    file2 = f"../../Datasets/SH1/models_output_bothG_isoD_{suffix}.txt"

    try:
        df1 = pd.read_csv(file1, sep="\t")
        df2 = pd.read_csv(file2, sep="\t")
    except FileNotFoundError as e:
        print(f"File not found: {e}. Skipping subplots for {suffix}...")
        ax1.set_title(f"Missing data for {suffix}")
        continue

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

    # Find the correct column for this isolated dimension
    valid_cols = [c for c in df1.columns if c != "Case"]
    col_to_plot = valid_cols[0] # Fallback to first non-Case column
    for c in valid_cols:
        if suffix.lower() in c.replace("_", "").lower():
            col_to_plot = c
            break

    values = df1_sub[col_to_plot].astype(float).values

    if values.std() > 0:
        try:
            kde_all = gaussian_kde(values)
            disagree_mask = votes_sub < 20

            if disagree_mask.sum() > 1:
                kde_disagree = gaussian_kde(values[disagree_mask])

                x_eval = np.linspace(values.min(), values.max(), 200)

                y_all = kde_all(x_eval)
                y_disagree = kde_disagree(x_eval)

                fraction = disagree_mask.sum() / len(values)
                print(f"[{col_to_plot} - {suffix}] Real fraction: {fraction}")

                y_disagree_scaled = y_disagree * fraction

                # --- WINDOW 1: ORIGINAL DENSITY PLOT ---
                ax1.plot(x_eval, y_all, color='black', linestyle='-', linewidth=1., label="Density: All Points")
                ax1.plot(
                    x_eval, y_disagree,
                    color='red', linestyle='-', linewidth=1.,
                    label=f"Density: Disagreement (${fraction*100:.1f}\\%$)"
                )

                # Marker at the maximum height of the red disagreement density curve
                max_disagree_idx = np.argmax(y_disagree)
                max_disagree_x = x_eval[max_disagree_idx]
                max_disagree_y = y_disagree[max_disagree_idx]

                # Marker added with a label so it appears as a legend entry inside the plot
                ax1.plot(
                    max_disagree_x,
                    max_disagree_y,
                    marker='o',
                    color='red',
                    linestyle='None',
                    markersize=6,
                    zorder=5,
                    label=(f"max density = {max_disagree_y:.3g}")
                )

                #ax1.plot(x_eval, y_disagree_scaled, color='red', linewidth=2, label=f"Disagreement (x{fraction:.2f})")
                #ax1.fill_between(x_eval, y_disagree_scaled, color='red', alpha=0.2)
                ax1.set_ylim(0, max(y_all.max(), y_disagree.max()) * 1.1)

                # CHANGE: legend placed OUTSIDE the plot
                ax1.legend(
                    bbox_to_anchor=(1.01, 1.0),
                    fontsize=10,
                    loc="upper left",
                    frameon=False
                )


        except Exception as e:
            print(f"Error in {col_to_plot}: {e}")
            pass

    # Titles and Scales for both windows
    latex_label = label_map.get(suffix, col_to_plot)
    #title_text = f"{latex_label} (log)" if col_to_plot in valid_cols[:4] else latex_label
    title_text = latex_label
    #if col_to_plot in valid_cols[:4]:
    #    ax1.set_xscale("log")
    for ax in [ax1]:
        ax1.set_title(title_text, fontsize=15)

    ax1.set_ylabel("Density")

fig1.tight_layout(pad=2.0)

#fig2.tight_layout(pad=3.0)

# Adjust original figures to accommodate layout and titles
# (right margin back to 0.72 to reserve space for the outside legend)
fig1.subplots_adjust(left=0.1, right=0.72, top=0.94, bottom=0.06)
#fig2.subplots_adjust(top=0.94)

plt.show()