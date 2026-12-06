import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, ScalarFormatter

x_col = 'C_out'
y_col = 'W_in'

files = ['Dripping_segundoBatch.txt', 'NJetCases_tercerBatch.txt', 'WJetCases_segundoBatch.txt']

colors = ['blue','green','orange']
labels = ['Dripping Cases','Narrowing Jet Cases','Widening Jet Cases']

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

plt.figure(figsize=(8, 5))

for idx, dataFile in enumerate(files):
    try:
        with open(dataFile, 'r') as f:
            lines = [line.strip().split() for line in f if line.strip()]
    except:
        break

    headers = lines[0]
    data = lines[1:]

    try:
        x_idx = headers.index(x_col)
        y_idx = headers.index(y_col)
    except ValueError as e:
        print(f"Column not found: {e}")
        exit(1)

    x_vals = []
    y_vals = []

    for row in data:
        if len(row) <= max(x_idx, y_idx):
            continue
        try:
            x_val = float(row[x_idx])
            y_val = float(row[y_idx])
            if x_val > 0 and y_val > 0:
                x_vals.append(x_val)
                y_vals.append(y_val)
        except ValueError:
            continue

    plt.scatter(x_vals, y_vals, color=colors[idx], marker='o', s=60, 
                edgecolors='black', linewidths=0.5, label=labels[idx])

plt.xlabel(r"$\mathscr{C}a_{out}$")
plt.ylabel(r"$\mathscr{W}_{in}$")
plt.title("Added Cases for Dataset Enrichment", fontsize=16)

plt.xscale('log')
plt.yscale('log')

plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0, 2.0, 5.0)))
plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())
plt.gca().xaxis.set_major_formatter(ScalarFormatter())

plt.plot([0.0004, 0.298], [1.8013, 1.8013], color='black', linestyle='-', linewidth=4)
plt.plot([0.298, 0.44], [1.8013, 0.0005], color='black', linestyle='-', linewidth=4)

x_min, y_min = 0.047, 0.035
x_max, y_max = 0.80, 20.0
plt.xlim(x_min, x_max)
plt.ylim(y_min, y_max)

plt.legend()
plt.tight_layout()
plt.show()