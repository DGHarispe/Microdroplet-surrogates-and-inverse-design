Scripts:
    plotC_outW_in_n6forPaper_pre.py   -> uses the FIRST evaluation of SH4
    plotC_outW_in_n6forPaper_post.py  -> uses the SECOND evaluation of SH4

Both plot Ca_out vs W_in (log-log), locating in the operating map the
synthetic cases whose ensemble uncertainty exceeds a threshold; points are
colored by c_v (or Std) with a darkslateblue-to-yellow colormap. The two
scripts differ only in the ensemble output file used (first_eval vs
second_eval).

Basic usage:
    cd Figures/S7
    python3 plotC_outW_in_n6forPaper_pre.py
    python3 plotC_outW_in_n6forPaper_post.py

Data: reads from the Datasets folder (Datasets/SH4), the tab-separated
files:
    synthetic_cases_isoD_2v_n6.txt                            (design
                                                              variables)
    first_eval/models_output_bothG_isoD_2v_n6.txt             (ensemble
                                                              output, pre)
    second_eval/models_output_bothG_isoD_2v_n6.txt            (ensemble
                                                              output, post)
Key options at the top:
    use_cv            -> True colors by c_v, False by Std
    metric_threshold  -> uncertainty cutoff in % (default 20); only points
                         above it are plotted