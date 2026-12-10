Scripts:
    plot_points_region_smaller_colored_v4.py
        Scatter plot (Ca_out vs W_in, log-log) where each point is colored
        by the change in the ensemble's diameter prediction error after
        retraining, Delta = DiffPost - DiffPre (green = improved,
        red = worsened), with a tanh-compressed colorbar. The regime-
        boundary lines are drawn.
    plotErrorDispersion_v3.py
        Scatter of the pre-retraining error |eps_d^1| vs the improvement
        Delta, with the Delta = 0 and Delta = -|eps_d^1| reference lines;
        optionally colored by c_v instead of Delta (`use_cv` switch).

Basic usage:
    cd Figures/15
    python3 plot_points_region_smaller_colored_v4.py
    python3 plotErrorDispersion_v3.py

Data: the Datasets folder is not accessed here; both scripts read the
tab-separated file in this same folder:
    cases_sim_vs_preds.txt
        combined simulation/prediction table (decimal comma), with header
        Case, C_out, W_in, sim_diam, pred_ed1, pred_ed2. Both scripts
        locate columns by name and compute percentual differences from
        simulated diameter, pred_ed1 and pred_ed2.
    completeDrippingSimAndPredictionsData.ods
        spreadsheet version of the same data (not read by the scripts).

Tuning options: k (color-curve steepness) and pct (saturation percentile)
at the top of each script.
