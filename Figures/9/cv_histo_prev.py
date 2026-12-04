import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# CONFIG
percentile_target = 0.95  # Set desired percentile here (e.g., 0.95 for 95th)

input_file = "../../Datasets/SH2/models_output_bothG_isoD_2v_n2.txt"

df = pd.read_csv(input_file, sep="\t")

# Calculate CV (Std / Mean)
cv_series = 100 * df["Std"] / (df["Mean"] + 1e-20)

# Optional: Drop NaN or Infinite values if present
cv_series = cv_series.replace([np.inf, -np.inf], np.nan).dropna()

threshold_value = cv_series.quantile(percentile_target)

print(f"{int(percentile_target*100)}th Percentile Threshold: {threshold_value:.2f}%")

plt.figure(figsize=(8, 6))

plt.rcParams.update({
    'axes.labelsize': 15,
    'xtick.labelsize': 14,
    'ytick.labelsize': 14,
    'font.size': 14,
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

#bin_width = 0.0005  # Every bin will be exactly 0.025 wide
#fixed_bins = np.arange(0.0, 0.8 + bin_width, bin_width)
#fixed_bins = np.linspace(0.0, cv_series.max(), 100)
fixed_bins = 100

plt.hist(cv_series, bins=fixed_bins, color="#ffc34aff", edgecolor='black', alpha=0.8)

plt.axvline(
    x=20.0,
    color='green',
    linestyle='--',
    linewidth=2,
    alpha=0.3,
    label=r"$c_v$ = 20\%"
)

plt.annotate(
	f'{int(percentile_target*100)}th Percentile\n('+r"$c_v$"+f' = {threshold_value:.2f}\\%)',
    xy=(70, 0.94),
    xycoords=('data', 'axes fraction'),
    xytext=(10, -15),
    textcoords='offset points', 
    color='royalblue',
    ha='right',
    va='top', fontsize=14
)

plt.title("Distribution of "+r"$c_v$"+" (\\%)", fontsize=16)
plt.xlabel("Coefficient of Variation (\\%)")
plt.ylabel("Frequency")

plt.legend(loc='upper right')

plt.xlim(0, cv_series.max())
#plt.ylim(0, 120)

plt.grid(axis='y', linestyle='--', alpha=0.7)

plt.tight_layout()
plt.show()