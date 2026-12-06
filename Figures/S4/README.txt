Script: PCA_3D.py
Projects the synthetic dataset into 3 principal components (PCA on
standardized features) and draws an interactive 3D scatter colored by
uncertainty (c_v by default, magma colormap), with an optional threshold to
fade or hide low-uncertainty points.

Basic usage:
    cd Figures/S4
    python3 PCA_3D.py

Data: reads from the Datasets folder (Datasets/S2), the tab-separated files:
    synthetic_cases_v2_forPaper_noKNN.txt      (feature columns, df_syn)
    models_output_bothG_v2_forPaper_noKNN.txt  (Mean/Std per case, df_out)
both merged on the "Case" column. Key options at the top:
    use_cv               -> True colors by c_v (%), False by Std
    apply_threshold      -> True fades points below threshold_val
    hide_below_threshold -> True removes them entirely
    threshold_val        -> cutoff value (default 10.0)
The output file pca3D.png is written to this folder.
