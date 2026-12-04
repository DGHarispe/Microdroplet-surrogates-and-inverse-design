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
# CHANGE 1: fig1 figsize changed from (10, ...) to (8, ...) to match version 2
fig1, axes1 = plt.subplots(n, 1, figsize=(10, 2.5*n), sharex=False)
#fig2, axes2 = plt.subplots(n, 1, figsize=(8, 2.5*n), sharex=False)

if n == 1:
    axes1 = [axes1]
    axes2 = [axes2]

fraction_keep_10 = 1.0

# Helper function to load and process a dataset source
def process_source_data(file1, file2, suffix, fraction_keep=1.0):
    df1 = pd.read_csv(file1, sep="\t")
    df2 = pd.read_csv(file2, sep="\t")

    votes_map = dict(zip(df2["Case"], df2["Max_Votes"]))
    votes = df1["Case"].map(votes_map).fillna(4)

    mask_10 = (votes == 20)
    indices_10 = np.where(mask_10)[0]

    N = len(indices_10)
    k = int(N * fraction_keep)

    if k > 0:
        selected_positions = np.linspace(0, N - 1, k, dtype=int)
        keep_10 = indices_10[selected_positions]
    else:
        keep_10 = np.array([], dtype=int)

    final_mask = (~mask_10).copy()
    final_mask.iloc[keep_10] = True

    df1_sub = df1[final_mask]
    votes_sub = votes[final_mask]

    valid_cols = [c for c in df1.columns if c != "Case"]
    col_to_plot = valid_cols[0]
    for c in valid_cols:
        if suffix.lower() in c.replace("_", "").lower():
            col_to_plot = c
            break

    values = df1_sub[col_to_plot].astype(float).values
    disagree_mask = votes_sub < 20

    return values, disagree_mask, col_to_plot


# Loop through subplots and suffixes simultaneously
#for ax1, ax2, suffix in zip(axes1, axes2, suffixes):
for ax1, suffix in zip(axes1, suffixes):
    # --- FILE PATHS FOR SOURCE 1 ---
    file1_src1 = f"../../Datasets/SH3/synthetic_cases_isoD_{suffix}.txt"
    file2_src1 = f"../../Datasets/SH3/first_eval/models_output_bothG_isoD_{suffix}.txt"

    # --- FILE PATHS FOR SOURCE 2 (Update these to match your second dataset naming) ---
    file1_src2 = f"../../Datasets/SH3/synthetic_cases_isoD_{suffix}.txt"
    file2_src2 = f"../../Datasets/SH3/second_eval/models_output_bothG_isoD_{suffix}.txt"

    # Process Source 1
    try:
        val1, mask_dis1, col1 = process_source_data(file1_src1, file2_src1, suffix, fraction_keep_10)
        has_src1 = True
    except FileNotFoundError as e:
        print(f"[Source 1] Missing data for {suffix}: {e}")
        has_src1 = False

    # Process Source 2
    try:
        val2, mask_dis2, col2 = process_source_data(file1_src2, file2_src2, suffix, fraction_keep_10)
        has_src2 = True
    except FileNotFoundError as e:
        print(f"[Source 2] Missing data for {suffix}: {e}")
        has_src2 = False

    if not has_src1 and not has_src2:
        ax1.set_title(f"Missing data for {suffix}")
        ax2.set_title(f"Missing data for {suffix}")
        continue

    # Determine common x-evaluation range across available sources
    all_vals = []
    if has_src1: all_vals.append(val1)
    if has_src2: all_vals.append(val2)
    combined_vals = np.concatenate(all_vals)
    x_eval = np.linspace(combined_vals.min(), combined_vals.max(), 200)

    # ----------------------------------------------------
    # --- PLOT SOURCE 1 ---
    # ----------------------------------------------------
    if has_src1 and val1.std() > 0:
        kde_all1 = gaussian_kde(val1)
        y_all1 = kde_all1(x_eval)

        if mask_dis1.sum() > 1:
            kde_dis1 = gaussian_kde(val1[mask_dis1])
            y_dis1 = kde_dis1(x_eval)
            frac1 = mask_dis1.sum() / len(val1)
            y_dis1_scaled = y_dis1 * frac1

            # Window 1: Density Plots (Source 1)
            # CHANGE 2: disagreement % added to the raw disagreement label
            ax1.plot(x_eval, y_all1, color='black', linestyle='-', linewidth=1.0, label="Density: All")
            ax1.plot(
                x_eval, y_dis1,
                color='red', linestyle='-.', linewidth=1.0,
                label=f"Density: Disagree (Before, ${frac1*100:.1f}\\%$)"
            )
            # CHANGE 3: scaled curve plot commented out
            # ax1.plot(x_eval, y_dis1_scaled, color='red', linewidth=2.0, label=f"Disagree Scaled (Src 1, x{frac1:.2f})")
            # CHANGE 4: scaled curve fill commented out
            # ax1.fill_between(x_eval, y_dis1_scaled, color='red', alpha=0.15)

            # CHANGE 5: marker at the maximum of the red disagreement density
            max_idx1 = np.argmax(y_dis1)
            ax1.plot(
                x_eval[max_idx1], y_dis1[max_idx1],
                marker='o', color='red', linestyle='None',
                markersize=6, zorder=5,
                label=(f"max density = {y_dis1[max_idx1]:.3g}")
            )

            ## Window 2: Probability Plots (Source 1)
            #prob_dis1 = np.clip(y_dis1_scaled / (y_all1 + 1e-10), 0, 1)
            #ax2.plot(x_eval, prob_dis1, color='blue', linewidth=2, label="P(Disagree) - Src 1")
            #ax2.fill_between(x_eval, prob_dis1, color='blue', alpha=0.1)

    # ----------------------------------------------------
    # --- PLOT SOURCE 2 (ADDED CURVES) ---
    # ----------------------------------------------------
    if has_src2 and val2.std() > 0:
        kde_all2 = gaussian_kde(val2)
        y_all2 = kde_all2(x_eval)

        if mask_dis2.sum() > 1:
            kde_dis2 = gaussian_kde(val2[mask_dis2])
            y_dis2 = kde_dis2(x_eval)
            frac2 = mask_dis2.sum() / len(val2)
            y_dis2_scaled = y_dis2 * frac2

            # Window 1: Overlay Source 2 y_disagree and y_disagree_scaled
            # CHANGE 2b: disagreement % added to the raw disagreement label
            ax1.plot(
                x_eval, y_dis2,
                color='darkorange', linestyle='--', linewidth=1.2,
                label=f"Density: Disagree (After, ${frac2*100:.1f}\\%$)"
            )
            # CHANGE 3b: scaled curve plot commented out
            # ax1.plot(x_eval, y_dis2_scaled, color='darkorange', linestyle='-', linewidth=2.0, label=f"Disagree Scaled (Src 2, x{frac2:.2f})")
            # CHANGE 4b: scaled curve fill commented out
            # ax1.fill_between(x_eval, y_dis2_scaled, color='darkorange', alpha=0.15)

            # CHANGE 5b: marker at the maximum of the orange disagreement density
            max_idx2 = np.argmax(y_dis2)
            ax1.plot(
                x_eval[max_idx2], y_dis2[max_idx2],
                marker='o', color='darkorange', linestyle='None',
                markersize=6, zorder=5,
                label=(f"max density = {y_dis2[max_idx2]:.3g}")
            )

            ## Window 2: Overlay Source 2 Probability
            #prob_dis2 = np.clip(y_dis2_scaled / (y_all2 + 1e-10), 0, 1)
            #ax2.plot(x_eval, prob_dis2, color='purple', linestyle='--', linewidth=2, label="P(Disagree) - Src 2")
            #ax2.fill_between(x_eval, prob_dis2, color='purple', alpha=0.08)

    # --- AXIS FORMATTING ---
    latex_label = label_map.get(suffix, suffix)
    ax1.set_title(latex_label, fontsize=15)
    #ax2.set_title(latex_label, fontsize=15)

    ax1.set_ylabel("Density")
    #ax2.set_ylabel("Probability")

    # CHANGE 6 (REVERTED): legend placed OUTSIDE the plot
    ax1.legend(bbox_to_anchor=(1.01, 1.0), fontsize=10, loc="upper left", frameon=False)
    #ax2.legend(loc="upper right", fontsize='x-small')
    #ax2.set_ylim(0, 1.05)

fig1.tight_layout(pad=2.0)
#fig2.tight_layout(pad=3.0)

# CHANGE 7 (REVERTED): right margin back to 0.72 to reserve space for the outside legend
fig1.subplots_adjust(left=0.1, right=0.72, top=0.94, bottom=0.06)
#fig2.subplots_adjust(top=0.94)

plt.show()