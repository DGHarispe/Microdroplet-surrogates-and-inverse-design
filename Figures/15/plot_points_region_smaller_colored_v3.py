import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, LogFormatterMathtext
from matplotlib.ticker import FuncFormatter
import numpy as np

# ==================================================
# CONFIGURATION
# ==================================================

x_col = 'C_out'
y_col = 'W_in'
color_cols = ['DiffPre', 'DiffPost']   # Δ = DiffPost − DiffPre

#data_file = 'set1_erroresPerc.txt'
#data_file = 'set1_1.1_erroresPerc.txt'
data_file = 'set_selected_erroresPerc_test.txt'

# --- color-curve tuning ---
k      = 1.7    # steepness at the origin (bigger = sharper, smaller = softer)
pct    = 85     # percentile of |Δ| that sits near saturation

# ==================================================
# READ DATA
# ==================================================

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
    pre_idx  = headers.index(color_cols[0])
    post_idx = headers.index(color_cols[1])
except ValueError as e:
    raise RuntimeError(f'Column not found: {e}')

x_vals, y_vals, deltas = [], [], []

for row in data:
    if len(row) <= max(x_idx, y_idx, pre_idx, post_idx):
        continue
    try:
        x_val  = float(row[x_idx].replace(',', '.'))
        y_val  = float(row[y_idx].replace(',', '.'))
        c_pre  = float(row[pre_idx].replace(',', '.'))
        c_post = float(row[post_idx].replace(',', '.'))

        if x_val > 0 and y_val > 0:
            x_vals.append(x_val)
            y_vals.append(y_val)
            deltas.append(c_post - c_pre)   # <0 => green , >0 => red
    except ValueError:
        continue

x_arr     = np.asarray(x_vals)
y_arr     = np.asarray(y_vals)
delta_arr = np.asarray(deltas)

if len(x_arr) == 0:
    raise RuntimeError('No valid data found.')

# ==================================================
# COLOR: tanh compression, then standard linear norm
# ==================================================

vscale = np.percentile(np.abs(delta_arr), pct)
if vscale == 0:
    vscale = 1.0

# Δ -> z in (-1, 1);  steepness controlled by k
z = np.tanh(k * delta_arr / vscale)

# ==================================================
# PLOT
# ==================================================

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
    cmap='RdYlGn_r',      # 0 -> green , 0.5 -> yellow , 1 -> red
    vmin=-1, vmax=1,      # standard, linear Normalize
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

# 2. Hide the minor sub-tick text labels entirely
plt.gca().xaxis.set_minor_formatter(plt.NullFormatter())

# 3. Apply the standard mathtext formatter
plt.gca().xaxis.set_major_formatter(LogFormatterMathtext())

ax.set_xlim(0.047, 0.80)
ax.set_ylim(0.035, 20.0)
ax.grid(True, which='both', linestyle='--', linewidth=0.5)

# Custom lines
ax.plot([0.0004, 0.298], [1.8013, 1.8013],
        color='black', linestyle='-', linewidth=3)
ax.plot([0.298, 0.44], [1.8013, 0.0005],
        color='black', linestyle='-', linewidth=3)

# ==================================================
# COLORBAR
# ==================================================

cbar = fig.colorbar(sc, ax=ax, extend='both', fraction=0.05, pad=0.02)
cbar.set_label(r"$\Delta$")

# Put ticks at meaningful Δ values (the colorbar itself is in z-space).
# Inverse of z = tanh(k Δ / vscale)  ->  Δ = vscale * arctanh(z) / k

#z_ticks = np.linspace(-0.95, 0.95, 7)
#delta_ticks = vscale * np.arctanh(z_ticks) / k

delta_ticks = np.array([-10, -5, -3, -2, -1, 0, 1, 2, 3, 5, 10])
z_ticks = np.tanh(k * delta_ticks / vscale)

cbar.set_ticks(z_ticks)
cbar.set_ticklabels([f'{d:.3g}' for d in delta_ticks])
#cbar.set_label(r'$\Delta = $ DiffPost $-$ DiffPre'
#               '\n(negative = improved → green)')

plt.tight_layout()
plt.show()