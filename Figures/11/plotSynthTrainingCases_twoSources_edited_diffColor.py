import pandas as pd
import matplotlib.pyplot as plt

from matplotlib.ticker import LogLocator, LogFormatterMathtext, ScalarFormatter


file_ref1 = "high_uncertainty_cases_bothG.txt"

#file_ref1 = "high_uncertainty_cases_grupoA.txt"
#file_ref2 = "high_uncertainty_cases_grupoB.txt"

file_mid1 = "drippingCases.txt"
file_mid2 = "newWJetCases.txt"

# Load data
df_ref1 = pd.read_csv(file_ref1, sep="\t")
#df_ref2 = pd.read_csv(file_ref2, sep="\t")

df_mid1 = pd.read_csv(file_mid1, sep="\t")
df_mid2 = pd.read_csv(file_mid2, sep="\t")

print(f"Loaded ref: {len(df_ref1)}")
#print(f"Loaded ref: {len(df_ref2)}")

print(f"Loaded mid: {len(df_mid1)}")
print(f"Loaded mid: {len(df_mid2)}")

# Plot
plt.figure(figsize=(8, 5))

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

# Regime boundary lines (same as your original script)
plt.plot([0.0004, 0.298], [1.8013, 1.8013],
         color='black', linestyle='-', linewidth=4)

plt.plot([0.298, 0.44], [1.8013, 0.0005],
         color='black', linestyle='-', linewidth=4)

# Axis limits
x_min, y_min = 0.047, 0.035
x_max, y_max = 0.80, 20.0
plt.xlim(x_min, x_max)
plt.ylim(y_min, y_max)

# Scatter plots

plt.scatter(df_ref1["C_out"], df_ref1["W_in"],
            c='lightgreen', alpha=0.4, s=10, label="High uncertainty synthetic cases")

#plt.scatter(df_ref2["C_out"], df_ref2["W_in"],
#            c='red', alpha=0.3, s=20, label="Reference (high_uncertainty_cases_grupoB)")

plt.scatter(df_mid1["C_out"], df_mid1["W_in"],
            c='red', alpha=0.5, s=8, label="Selected interpolated combinations (Dripping)")

plt.scatter(df_mid2["C_out"], df_mid2["W_in"],
            c='blue', alpha=0.5, s=8, label="Selected interpolated combinations (Widening Jet)")

# Scales and labels

plt.xscale('log')
plt.yscale('log')

#plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0,)))
#plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())
#plt.gca().xaxis.set_major_formatter(LogFormatterMathtext())
plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0, 2.0, 5.0)))
plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())
plt.gca().xaxis.set_major_formatter(ScalarFormatter())

plt.xlabel(r"$\mathscr{C}a_{out}$")
plt.ylabel(r"$\mathscr{W}_{in}$")
plt.title("High Uncertainty Cases vs Interpolated Cases", fontsize=15)

plt.legend()
#plt.grid(True, which="both", ls="-", alpha=0.2)

plt.tight_layout()
plt.show()