import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, LogFormatterMathtext
from matplotlib.ticker import FuncFormatter
import numpy as np

x_col = 'C_out'
y_col = 'W_in'
sim_col = 'sim_diam'
pre_col = 'pred_ed1'
post_col = 'pred_ed2'

data_file = 'cases_sim_vs_preds.txt'

k      = 1.7    # steepness at the origin (bigger = sharper, smaller = softer)
pct    = 85     # percentile of |Δ| that sits near saturation

try:
    with open(data_file, 'r') as f:
        lines = [line.strip().split() for line in f if line.strip()]
except Exception as e:
    raise RuntimeError(f'Could not read {data_file}: {e}')

headers = lines[0]
data    = lines[1:]

try:
    x_idx    = headers.index(x_col)
    y_idx    = headers.index(y_col)
    sim_idx  = headers.index(sim_col)
    pre_idx  = headers.index(pre_col)
    post_idx = headers.index(post_col)
except ValueError as e:
    raise RuntimeError(f'Column not found: {e}')

x_vals, y_vals, deltas = [], [], []

for row in data:
    if len(row) <= max(x_idx, y_idx, sim_idx, pre_idx, post_idx):
        continue
    try:
        x_val    = float(row[x_idx].replace(',', '.'))
        y_val    = float(row[y_idx].replace(',', '.'))
        sim_diam = float(row[sim_idx].replace(',', '.'))
        pred_ed1 = float(row[pre_idx].replace(',', '.'))
        pred_ed2 = float(row[post_idx].replace(',', '.'))

        if x_val > 0 and y_val > 0 and sim_diam != 0:
            diffpre  = abs(100.0 - pred_ed1 * 100.0 / sim_diam)
            diffpost = abs(100.0 - pred_ed2 * 100.0 / sim_diam)

            x_vals.append(x_val)
            y_vals.append(y_val)
            deltas.append(diffpost - diffpre)   # <0 => green , >0 => red
    except ValueError:
        continue

x_arr     = np.asarray(x_vals)
y_arr     = np.asarray(y_vals)
delta_arr = np.asarray(deltas)

if len(x_arr) == 0:
    raise RuntimeError('No valid data found.')

vscale = np.percentile(np.abs(delta_arr), pct)
if vscale == 0:
    vscale = 1.0

# Δ -> z in (-1, 1);  steepness controlled by k
z = np.tanh(k * delta_arr / vscale)

plt.rcParams.update({
    'axes.labelsize': 15,
    'xtick.labelsize': 14,
    'ytick.labelsize': 14,
    'font.size': 10,
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage[mathscr]{euscript}"
})

fig, ax = plt.subplots(figsize=(10, 6))

print(f"Plotting {x_arr.size} points!\n")

sc = ax.scatter(
    x_arr, y_arr,
    c=z,
    cmap='RdYlGn_r',      # -1 -> green , 0 -> yellow , 1 -> red
    vmin=-1, vmax=1,
    marker='o',
    s=60,
    edgecolors='black',
    linewidths=0.3,
)

ax.set_title('Retrained ensemble: change in diameter prediction error', fontsize=16)
ax.set_xlabel(r"$\mathscr{C}a_{out}$")
ax.set_ylabel(r"$\mathscr{W}_{in}$")

ax.set_xscale('log')
ax.set_yscale('log')

plt.gca().xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0,)))
plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())
plt.gca().xaxis.set_major_formatter(LogFormatterMathtext())

ax.set_xlim(0.047, 0.80)
ax.set_ylim(0.035, 20.0)
ax.grid(True, which='both', linestyle='--', linewidth=0.5)

ax.plot([0.0004, 0.298], [1.8013, 1.8013],
        color='black', linestyle='-', linewidth=3)
ax.plot([0.298, 0.44], [1.8013, 0.0005],
        color='black', linestyle='-', linewidth=3)

cbar = fig.colorbar(sc, ax=ax, extend='both', fraction=0.05, pad=0.02)
cbar.set_label(r"$\Delta$")

delta_ticks = np.array([-10, -5, -3, -2, -1, 0, 1, 2, 3, 5, 10])
z_ticks = np.tanh(k * delta_ticks / vscale)

cbar.set_ticks(z_ticks)
cbar.set_ticklabels([f'{d:.3g}' for d in delta_ticks])

plt.tight_layout()
plt.show()