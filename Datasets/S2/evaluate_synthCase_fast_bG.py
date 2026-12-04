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

# 1. CHANGED: Combine models from both groups
base_dirs = ["grupoA", "grupoB"]
folders = []

for bd in base_dirs:
    if os.path.exists(bd):
        group_folders = sorted([os.path.join(bd, f) for f in os.listdir(bd) if f.isdigit()])
        folders.extend(group_folders)

#input_file = "synthetic_cases_isoD_2v_n3.txt"
#input_file = "synthetic_cases_v2_forPaper.txt"
#input_file = "synthetic_cases_isoD_2v_n7.txt"
#input_file = "synthetic_cases_isoD_2v_n6_filtered.txt"
input_file = "synthetic_cases_v2_forPaper_noKNN.txt"

# 2. CHANGED: Output filename to reflect the combined groups
#out_file = "models_output_bothG_isoD_2v_n3.txt"
#out_file = "models_output_bothG_v2_forPaper.txt"
#out_file = "models_output_bothG_isoD_2v_n7.txt"
#out_file = "models_output_bothG_isoD_2v_n6_filtered.txt"
out_file = "models_output_bothG_v2_forPaper_noKNN.txt"

# 1. LOAD DATA ONCE
data = np.loadtxt(input_file, skiprows=1)
case_ids = data[:, 0].astype(int)
X = data[:, 1:].astype(np.float32) # shape (N, 7)

# 2. VECTORIZED PRE-PROCESSING
# Check for invalid values across the entire batch instantly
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
    # Extract the group name (e.g., "grupoA" or "grupoB") from the folder path
    group_name = os.path.basename(os.path.dirname(folder))
    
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
    
    # 3. CHANGED: Prepend group name to column so NN1 from A doesn't overwrite NN1 from B
    col_name = f"NN_{group_name}_{model_id}"
    output_dict[col_name] = y

# 4. AGGREGATE RESULTS & SAVE
outputs_array = np.array(all_outputs) # shape (n_models, n_cases)

# Calculate stats across the model axis (axis 0)
output_dict["Mean"] = np.mean(outputs_array, axis=0)
output_dict["Std"] = np.std(outputs_array, axis=0)

df_outputs = pd.DataFrame(output_dict)

#df_outputs[["Mean", "Std"]] = df_outputs[["Mean", "Std"]].round(10)

df_outputs.to_csv(out_file, index=False, sep="\t")

print(f"Saved results to {out_file}")