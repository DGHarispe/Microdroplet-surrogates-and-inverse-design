Scripts:
    cv_histo_comparison_I.py   -> compares the SH4 datasets
    cv_histo_comparison_II.py  -> compares the SH5 datasets

Both scripts overlay the c_v = 100*Std/Mean (%) distributions of the
ensemble diameter predictions BEFORE and AFTER enrichment (blue vs red
overlaid histograms), print the 95th percentile and maximum c_v of each
group, and mark the 20% reference line.

Basic usage:
    cd Figures/13
    python3 cv_histo_comparison_I.py
    python3 cv_histo_comparison_II.py

Data: reads from the Datasets folder (tab-separated ensemble outputs with
Mean and Std columns; paths set at the top of each script):
    I   -> Datasets/SH4/first_eval/models_output_bothG_isoD_2v_n6.txt
           Datasets/SH4/second_eval/models_output_bothG_isoD_2v_n6.txt
    II  -> Datasets/SH5/first_eval/models_output_bothG_isoD_2v_n3.txt
           Datasets/SH5/second_eval/models_output_bothG_isoD_2v_n3.txt
The percentile used for the annotation can be changed via
`percentile_target` (default 0.95).
