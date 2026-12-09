import os
import numpy as np
import torch
import torch.nn as nn

# =============================== CONFIG

INPUT_FILE  = "selected_lowUncertainty_filtered_selection_reordenado_fxN.txt"
#OUTPUT_FILE = "results_sel_lowUnc_filt_selection_reord_fxN_pre.txt"
OUTPUT_FILE = "results_sel_lowUnc_filt_selection_reord_fxN_post.txt"

BOUNDS = [
    [0.047, 0.8],
    [0.035, 20.0],
    [0.0199242, 3.59293],
    [0.168162, 8.95161],
    [0.00890, 0.09500],
    [0.00089, 0.08900],
    [0.5e-5, 2.5e-5]
]

GENE_NAMES = ["C_out", "W_in", "u_out", "u_in", "mu_out", "mu_in", "radius_in"]

rho_in  = 997.0
rho_out = 965.0
radius_out = 10e-5
SIGMA = 40e-3

tStudentVal = 2.093

# =============================== DNNs

class DNN_reg(nn.Module):
    def __init__(self):
        super(DNN_reg, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(7, 30),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(30, 3)
        )

    def forward(self, x):
        return self.net(x)

def load_ensemble(base_dirs, model_class, device, is_reg=False):
    ensemble = []
    for bd in base_dirs:
        if not os.path.exists(bd):
            print(f"Warning: Directory '{bd}' not found. Skipping.")
            continue
        folders = sorted([os.path.join(bd, f) for f in os.listdir(bd) if f.isdigit()])
        for folder in folders:
            model_id = os.path.basename(folder)
            model = model_class().to(device)
            model_path = os.path.join(folder, f"best_model_{model_id}.pth")
            model.load_state_dict(torch.load(model_path, map_location=device, weights_only=True))
            model.eval()

            model_data = {
                "model": model,
                "X_mean": np.load(os.path.join(folder, f"X_mean_{model_id}.npy")).astype(
                    np.float64 if not is_reg else np.float32),
                "X_std": np.load(os.path.join(folder, f"X_std_{model_id}.npy")).astype(
                    np.float64 if not is_reg else np.float32)
            }
            if not is_reg:
                model_data["y_mean"] = np.load(os.path.join(folder, f"y_mean_{model_id}.npy"))
                model_data["y_std"]  = np.load(os.path.join(folder, f"y_std_{model_id}.npy"))

            ensemble.append(model_data)

    print(f"Loaded {len(ensemble)} models into the ensemble for {'regimes' if is_reg else 'diameter'}.")
    return ensemble

def predict_reg(params, model_reg, X_mean_reg, X_std_reg, device, return_prob=False):
    params = np.asarray(params, dtype=np.float32, copy=True)
    if params.ndim == 1:
        params = params[None, :]
    if params.shape[1] != 7:
        raise ValueError(f"Expected parameter shape (N,7), got {params.shape}")

    params[:, 4] = np.log(params[:, 4] + 1e-12)
    params[:, 5] = np.log(params[:, 5] + 1e-12)

    X_norm = (params - X_mean_reg) / X_std_reg
    X_tensor = torch.from_numpy(X_norm).to(device)

    with torch.no_grad():
        logits = model_reg(X_tensor)
        probs = torch.softmax(logits, dim=1)
        pred_class = probs.argmax(dim=1)

    if return_prob:
        return pred_class.cpu().numpy(), probs.cpu().numpy()
    return pred_class.cpu().numpy()

def class_decision(pred_classes, pred_probs):
    pred_classes = np.asarray(pred_classes)
    pred_probs   = np.asarray(pred_probs)

    n_models, n_cases = pred_classes.shape
    n_classes = pred_probs.shape[-1]

    consensus  = np.zeros(n_cases, dtype=int)
    max_votes  = np.zeros(n_cases, dtype=int)

    for i in range(n_cases):
        counts = np.bincount(pred_classes[:, i], minlength=n_classes)
        max_count = np.max(counts)
        max_votes[i] = max_count

        tied_classes = np.where(counts == max_count)[0]
        if len(tied_classes) == 1:
            consensus[i] = tied_classes[0]
            continue

        class_scores = np.zeros(n_classes)
        for m in range(n_models):
            class_scores += pred_probs[m, i]

        consensus[i] = tied_classes[np.argmax(class_scores[tied_classes])]

    return consensus, max_votes


# =============================== BATCH EVALUATION
def evaluate_cases(cases,
                   ensemble_reg, device):
    """cases: (N, 7) columns = C_out, W_in, u_out, u_in, mu_out, mu_in, radius_in"""

    C_out      = cases[:, 0]
    W_in       = cases[:, 1]
    mu_out     = cases[:, 4]
    mu_in      = cases[:, 5]
    radius_in  = cases[:, 6]

    # --- Regime ensemble ---
    all_reg_outputs = []
    all_reg_probs   = []
    for m_data in ensemble_reg:
        pred_classes, pred_probs = predict_reg(
            cases, m_data["model"], m_data["X_mean"], m_data["X_std"],
            device, return_prob=True
        )
        all_reg_outputs.append(pred_classes)
        all_reg_probs.append(pred_probs)


    reg_outputs_array = np.array(all_reg_outputs)   # (n_reg_models, N)
    reg_probs_array   = np.array(all_reg_probs)     # (n_reg_models, N, 3)

    high_conf0_votes    = np.sum(reg_probs_array[:, :, 0] > 0.75, axis=0)
    votes_class_0       = np.sum(reg_outputs_array == 0, axis=0)
    avg_prob_class_0    = np.mean(reg_probs_array[:, :, 0], axis=0)
    std_prob_class_0    = np.std(reg_probs_array[:, :, 0], axis=0)

    consClasses, maxClassVotes = class_decision(reg_outputs_array, reg_probs_array)

    return {
        "consensus_class": consClasses,
        "max_class_votes": maxClassVotes,
        "votes_class_0": votes_class_0,
        "avg_prob_class_0": avg_prob_class_0,
        "std_prob_class_0": std_prob_class_0,
        "high_conf0_votes": high_conf0_votes,
    }


# =============================== MAIN
if __name__ == "__main__":
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    #reg_dirs = [
    #    "../../regimePrediction/10NN/grupoA",
    #    "../../regimePrediction/10NN/grupoB"
    #]
	
    reg_dirs = [
        "../../regimePrediction/10NN_2da/grupoA",
        "../../regimePrediction/10NN_2da/grupoB"
    ]

    print("Loading Regimes Ensemble...")
    ensemble_reg = load_ensemble(reg_dirs, DNN_reg, device, is_reg=True)

    if not ensemble_reg:
        raise RuntimeError("One or both ensembles failed to load.")

    # ---- Read input file (tab-separated, header on row 0) ----
    data = np.loadtxt(INPUT_FILE, skiprows=1)

    case_nums   = data[:, 0].astype(int)
    C_out       = data[:, 1]
    W_in        = data[:, 2]
    mu_out      = data[:, 4]
    mu_in       = data[:, 3]
    radius_in   = data[:, 5]

    # ---- Compute velocities from the other variables (same as PSO_Basic) ----
    u_out = SIGMA * C_out / mu_out
    u_in  = np.sqrt(SIGMA * W_in / (rho_in * 2 * radius_in))

    cases = np.column_stack([C_out, W_in, u_out, u_in, mu_out, mu_in, radius_in])

    print(f"Evaluating {len(case_nums)} cases...")
    res = evaluate_cases(cases, ensemble_reg, device)

    # ---- Save results ----
    header_cols = [
        "Case", "C_out", "W_in", "u_out", "u_in",
        "mu_out", "mu_in", "radius_in", 
        "class", "maxClassVotes", "votes_class_0",
        "avgProb_class0", "stdProb_class0", "highConf0_votes"
    ]

    with open(OUTPUT_FILE, "w") as f:
        f.write("\t".join(header_cols) + "\n")
        for i in range(len(case_nums)):
            row = [
                case_nums[i],
                C_out[i], W_in[i], u_out[i], u_in[i],
                mu_out[i], mu_in[i], radius_in[i],
                res["consensus_class"][i], res["max_class_votes"][i],
                res["votes_class_0"][i],
                res["avg_prob_class_0"][i], res["std_prob_class_0"][i],
                res["high_conf0_votes"][i],
            ]
            f.write("\t".join(str(x) for x in row) + "\n")

    print(f"Results written to: {OUTPUT_FILE}")