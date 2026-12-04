import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# CONFIG
percentile_target = 0.95

# Input files
fileA = "../../Datasets/SH5/first_eval/models_output_bothG_isoD_2v_n3.txt"
fileB = "../../Datasets/SH5/second_eval/models_output_bothG_isoD_2v_n3.txt"

# ------------------------
# Read data
# ------------------------
dfA = pd.read_csv(fileA, sep="\t")
dfB = pd.read_csv(fileB, sep="\t")

cvA = 100*(dfA["Std"] / (dfA["Mean"] + 1e-20))#.replace([np.inf, -np.inf], np.nan).dropna()
cvB = 100*(dfB["Std"] / (dfB["Mean"] + 1e-20))#.replace([np.inf, -np.inf], np.nan).dropna()

thresholdA = cvA.quantile(percentile_target)
thresholdB = cvB.quantile(percentile_target)

print(f"Group A {int(percentile_target*100)}th percentile: {thresholdA:.4f}")
print(f"Group B {int(percentile_target*100)}th percentile: {thresholdB:.4f}")

print(f"Group A maximum CV: {cvA.max():.4f}")
print(f"Group B maximum CV: {cvB.max():.4f}")

# ------------------------
# Plot
# ------------------------
plt.figure(figsize=(5,5))

plt.rcParams.update({
    'axes.labelsize': 14,
    'xtick.labelsize': 13,
    'ytick.labelsize': 13,
    'font.size': 11,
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

bin_width = 0.25
fixed_bins = np.arange(0.0, max(cvA.max(), cvB.max()) + bin_width, bin_width)

# ------------------------
# Group A
# ------------------------
plt.hist(
    cvA,
    bins=fixed_bins,
    color="royalblue",
    alpha=0.35,
    edgecolor="none",
    label="Pre-enrichment diameter ensemble"
)

plt.hist(
    cvA,
    bins=fixed_bins,
    histtype="step",
    color="royalblue",
    linewidth=2
)

# ------------------------
# Group B
# ------------------------
plt.hist(
    cvB,
    bins=fixed_bins,
    color="tomato",
    alpha=0.35,
    edgecolor="none",
    label="Post-enrichment diameter ensemble"
)

plt.hist(
    cvB,
    bins=fixed_bins,
    histtype="step",
    color="tomato",
    linewidth=2
)

# ------------------------
# Percentile lines
# ------------------------
plt.axvline(
    x=20, 
    color='green', 
    linestyle='--', 
    linewidth=2,
    alpha=0.3,
    label=r"$c_v$ = 20\%"
    #label=f'{int(percentile_target*100)}th Percentile\n(CV = {threshold_value:.4f})'
)

# ------------------------
# Formatting
# ------------------------
#plt.title(r"Distribution of $c_v$ (\%)", fontsize=15)
plt.xlabel(r"$c_v$ (\%)")
plt.ylabel("Frequency")

plt.xlim(0, 40) #max(cvA.max(), cvB.max())) #0.5)
plt.ylim(0,57000)

plt.grid(axis='y', linestyle='--', alpha=0.7)

# ------------------------
# Annotations
# ------------------------
y = plt.ylim()[1]


plt.annotate(
    f'{int(percentile_target*100)}th Percentile\n('+"$c_v$"+f' = {thresholdA:.2f}\n'+r" Max $c_v$"+f': {cvA.max():.2f})',
    xy=(0.97, 0.78), xycoords='axes fraction',   # <-- top-right, inside the axes
    ha='right', va='top',                         # <-- text grows left & down
    color='blue', fontsize=11,
    bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
              edgecolor="lightgray", alpha=0.85),
)

plt.annotate(
    f'{int(percentile_target*100)}th Percentile\n('+"$c_v$"+f' = {thresholdB:.2f}\n'+r" Max $c_v$"+f': {cvB.max():.2f})',
    xy=(0.97, 0.64), xycoords='axes fraction',   # <-- just below the first block
    ha='right', va='top',
    color='red', fontsize=11,
    bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
              edgecolor="lightgray", alpha=0.85),
)

plt.legend(loc="upper right", fontsize=11)
plt.tight_layout()
plt.show()