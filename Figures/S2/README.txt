Script: plotVarRanges_synth_paper.py
For each design variable it draws a horizontal strip of points (one row per
variable) where color encodes the number of consensus votes (red = few,
green = many), showing how the sampled ranges of the synthetic dataset are
distributed across confidence levels.

Basic usage:
    cd Figures/S2
    python3 plotVarRanges_synth_paper.py

Data: reads from the Datasets folder (Datasets/S1), the tab-separated files:
    synthetic_cases_1.txt      (design variables, df1)
    models_output_bothG.txt    (Max_Votes per case, df2)
Key options at the top of the script:
    votes_tresh       -> only cases with votes below this value are drawn
                         (default 18)
    fraction_keep_20  -> fraction of unanimous (votes == 20) cases kept
                         (default 0.05)
The columns u_in and u_out are skipped automatically.
