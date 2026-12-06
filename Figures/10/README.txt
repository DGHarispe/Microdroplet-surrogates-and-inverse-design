Script: plotC_outW_in.py
Scatter plot of Ca_out vs W_in (log-log) locating, in the operating map,
the synthetic cases whose ensemble uncertainty exceeds a threshold. Points
are colored by c_v (or Std) with a darkslateblue-to-yellow colormap and the
regime-boundary lines are drawn.

Basic usage:
    cd Figures/10
    python3 plotC_outW_in.py

Data: reads from the Datasets folder (Datasets/SH2), the tab-separated files:
    synthetic_cases_isoD_2v_n2.txt          (design variables C_out, W_in)
    models_output_bothG_isoD_2v_n2.txt      (Mean/Std per case)
(commented alternatives for other datasets are right below in the script).
Key options at the top of the script:
    use_cv            -> True colors by c_v, False by Std
    metric_threshold  -> uncertainty cutoff in % (default 20); only points
                         above it are plotted