import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.colors as mcolors
from scipy.stats import gaussian_kde

suffixes = [
    "Cout",
    "Win",
    "muin",
    "muout",
    "radiusin"
]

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

fig1, axes1 = plt.subplots(n, 1, figsize=(8.5, 2.5*n), sharex=False)

if n == 1:
    axes1 = [axes1]
    axes2 = [axes2]

votes_tresh = 21	#samples with a number of consensus votes smaller than this will be considered
fraction_keep_20 = 1.      # fraction of "completely sure"
base_color = np.array(mcolors.to_rgb("green"))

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

    votes_map = dict(zip(df2["Case"], df2["Max_Votes"]))
    votes = df1["Case"].map(votes_map).fillna(4)

    mask_10 = (votes == 20)
    indices_10 = np.where(mask_10)[0]

    N = len(indices_10)
    k = int(N * fraction_keep_20)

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

                ax1.plot(x_eval, y_all, color='black', linestyle='-', linewidth=1., label="Density: All Points")
                ax1.plot(
                    x_eval, y_disagree,
                    color='red', linestyle='-', linewidth=1.,
                    label=f"Density: Disagreement (${fraction*100:.1f}\\%$)"
                )

                max_disagree_idx = np.argmax(y_disagree)
                max_disagree_x = x_eval[max_disagree_idx]
                max_disagree_y = y_disagree[max_disagree_idx]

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

                ax1.set_ylim(0, max(y_all.max(), y_disagree.max()) * 1.1)

                ax1.legend(
                    bbox_to_anchor=(1.01, 1.0),
                    fontsize=10,
                    loc="upper left",
                    frameon=False
                )


        except Exception as e:
            print(f"Error in {col_to_plot}: {e}")
            pass

    latex_label = label_map.get(suffix, col_to_plot)
    title_text = latex_label
    for ax in [ax1]:
        ax1.set_title(title_text, fontsize=15)

    ax1.set_ylabel("Density")

fig1.tight_layout(pad=2.0)

fig1.subplots_adjust(left=0.1, right=0.72, top=0.94, bottom=0.06)

plt.show()
