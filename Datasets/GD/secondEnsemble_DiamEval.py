import os
import numpy as np
import matplotlib.pyplot as plt
import torch
import torch.nn as nn
import pandas as pd

# MODEL
class DNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(7, 40, dtype=torch.float32),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(40, 5, dtype=torch.float32),
            nn.ReLU(),
            nn.Linear(5, 1, dtype=torch.float32)
        )

    def forward(self, x):
        return self.model(x)

# ---------------- MAIN EXECUTION ----------------
device = torch.device("cpu")

# Locate & Load Models from multiple groups
base_dirs = ["../../Ensembles/Ed2"]

folders = []
for base_dir in base_dirs:
    if os.path.exists(base_dir):
        folders.extend(
            [os.path.join(base_dir, f) for f in os.listdir(base_dir) if f.isdigit()]
        )
folders = sorted(folders)

# Input/Output Files
input_file = "selectedDrippingCases.txt"
out_file = "second_eval/models_output_diamTest.txt"

# Physics Constants
rho_in = 997.0
SIGMA = 40e-3

# 1. LOAD DATA ONCE & COMPUTE MISSING VARIABLES
data = np.loadtxt(input_file, skiprows=1)
case_ids = data[:, 0].astype(int)

# Assuming input columns without u_in and u_out are ordered as:
# [Case, C_out, W_in, mu_in, mu_out, radius_in]
C_out     = data[:, 1]
W_in      = data[:, 2]
mu_in     = data[:, 3]
mu_out    = data[:, 4]
radius_in = data[:, 5]

# Compute derived variables
u_in = np.sqrt(SIGMA * W_in / (rho_in * 2 * radius_in))
u_out = SIGMA * C_out / mu_out

# Reconstruct the 7-column feature matrix in the required order:
# ["C_out", "W_in", "u_out", "u_in", "mu_out", "mu_in", "radius_in"]
X = np.column_stack((C_out, W_in, u_out, u_in, mu_out, mu_in, radius_in)).astype(np.float32)

# 2. VECTORIZED PRE-PROCESSING
# Check for invalid values across the entire batch instantly (mu_out is index 4, mu_in is index 5)
if np.any(X[:, 4] <= 0) or np.any(X[:, 5] <= 0):
    invalid_rows = np.where((X[:, 4] <= 0) | (X[:, 5] <= 0))[0]
    raise ValueError(f"Invalid log input (<= 0) found at indices: {invalid_rows}")

# Apply log transform to all rows simultaneously
X[:, 4] = np.log(X[:, 4] + 1e-12)
X[:, 5] = np.log(X[:, 5] + 1e-12)

# 3. BATCH INFERENCE LOOP
output_dict = {"Case": case_ids}
all_outputs = []

for folder in folders:
    model_id = os.path.basename(folder)
    group_name = os.path.basename(os.path.dirname(folder)) # e.g., "grupoA"
    
    # Load model parameters
    model_dia = DNN().to(device)
    model_dia.load_state_dict(
        torch.load(os.path.join(folder, f"best_model_{model_id}.pth"), map_location=device)
    )
    model_dia.eval()

    # Load normalization statistics
    X_mean = np.load(os.path.join(folder, f"X_mean_{model_id}.npy")).astype(np.float32)
    X_std  = np.load(os.path.join(folder, f"X_std_{model_id}.npy")).astype(np.float32)
    y_mean = np.load(os.path.join(folder, f"y_mean_{model_id}.npy")).astype(np.float32)
    y_std  = np.load(os.path.join(folder, f"y_std_{model_id}.npy")).astype(np.float32)

    # Normalize entire dataset
    X_norm = (X - X_mean) / X_std
    
    # Convert entire dataset to a single Tensor
    X_tensor = torch.tensor(X_norm, dtype=torch.float32).to(device)

    # Predict entire dataset in one pass
    with torch.no_grad():
        y_tensor = model_dia(X_tensor)
        y_scaled = y_tensor.squeeze().cpu().numpy()
        
    # Un-normalize entire output array
    y = y_scaled * y_std + y_mean
    
    all_outputs.append(y)
    
    # Prefix output column with group name to prevent overwriting if model IDs overlap
    output_dict[f"NN_{group_name}_{model_id}"] = y

# 4. AGGREGATE RESULTS & SAVE
outputs_array = np.array(all_outputs) # shape (n_models, n_cases)

# Calculate stats across the model axis (axis 0)
output_dict["Mean"] = np.mean(outputs_array, axis=0)
output_dict["Std"] = np.std(outputs_array, axis=0)

df_outputs = pd.DataFrame(output_dict)

# Round the aggregate statistics 
#df_outputs[["Mean", "Std"]] = df_outputs[["Mean", "Std"]].round(10)

df_outputs.to_csv(out_file, index=False, sep="\t")

print(f"Saved results to {out_file}")
