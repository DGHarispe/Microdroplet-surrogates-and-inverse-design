Scripts:
    plot_points_region_smaller_colored_v3.py
        Scatter plot (Ca_out vs W_in, log-log) where each point is colored
        by the change in the ensemble's diameter prediction error after
        retraining, Delta = DiffPost - DiffPre (green = improved,
        red = worsened), with a tanh-compressed colorbar.
    plotErrorDispersion_v2.py
        Scatter of the pre-retraining error |eps_d^1| vs the improvement
        Delta, with the Delta = 0 and Delta = -|eps_d^1| reference lines;
        optionally colored by c_v instead of Delta.

Basic usage:
    cd Figures/15
    python3 plot_points_region_smaller_colored_v3.py
    python3 plotErrorDispersion_v2.py

Data: the Datasets folder is not accessed here; the scripts read the
tab-separated files in this same folder:
    plot_points_region_smaller_colored_v3.py reads
        set_selected_erroresPerc_test.txt  (variable `data_file`), whose
        header contains C_out, W_in, DiffPre and DiffPost.
    plotErrorDispersion_v2.py reads errorDiffsTotal.txt (columns: case
        number, DiffPre, DiffPost; decimal comma converted automatically).

Tuning options: k (color-curve steepness) and pct (saturation percentile)
at the top of each script.
