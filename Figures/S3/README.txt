Script: KDE_bothG_isoD_v2.py
For each design variable (Ca_out, W_in, mu_in, mu_out, radius_in) it draws
one subplot with kernel-density estimates of the full synthetic dataset
(black curve) and of the subset where the ensemble disagreed (Max_Votes <
20, red curve), marking the peak of the disagreement density.

Basic usage:
    cd Figures/S3
    python3 KDE_bothG_isoD_v2.py

Data: reads from the Datasets folder (Datasets/SH1), for each variable
`suffix` in the list `suffixes` at the top of the script, the pair of
tab-separated files:
    synthetic_cases_isoD_<suffix>.txt           (design variables)
    models_output_bothG_isoD_<suffix>.txt       (ensemble output with
                                                 Max_Votes per case)
Missing files are reported and skipped. Adjust `fraction_keep_20` (how much
of the unanimous subset is kept) or `votes_tresh` if needed.

Note: this is an identical copy of Figures/8/KDE_bothG_isoD_v2.py.