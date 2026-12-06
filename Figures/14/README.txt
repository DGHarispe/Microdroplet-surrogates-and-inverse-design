Script: plotComparisonReg_PreVsPost.py
Scatter plot (Ca_out vs W_in, log-log) of the cases whose regime prediction
changed after retraining the ensemble, colored by status: Fixed (green),
Unaffected (light green), Unfixed (orange) or Degraded (red). The
regime-boundary lines are drawn.

Basic usage:
    cd Figures/14
    python3 plotComparisonReg_PreVsPost.py

Data: the Datasets folder is not accessed here; the script reads the
whitespace-separated file in this same folder,
    comparisonReg_PreVsPost.txt
Its first line must be a header containing the columns C_out, W_in and
Status (Status codes: 2 = Fixed, 1 = Unaffected, -1 = Unfixed,
-2 = Degraded; color mapping defined in `status_map`). The file list can be
extended via the `files` variable.
