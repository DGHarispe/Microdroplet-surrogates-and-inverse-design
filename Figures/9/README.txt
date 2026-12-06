Script: cv_histo_prev.py
Draws the distribution of c_v = 100*Std/Mean (%) of the ensemble's
diameter predictions, marks the 20% uncertainty threshold (green dashed
line) and annotates a chosen percentile of the distribution.

Basic usage:
    cd Figures/9
    python3 cv_histo_prev.py

Data: reads from the Datasets folder (Datasets/SH2):
    models_output_bothG_isoD_2v_n2.txt   (ensemble output; needs the Mean
                                          and Std columns per case)
(change the variable `input_file` at the top). The percentile used for the
annotation can be changed via `percentile_target` (default 0.95).