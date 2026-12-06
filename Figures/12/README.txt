Script: KDE_bothG_isoD_contrast_v2.py
For each design variable (Ca_out, W_in, mu_in, mu_out, radius_in) it draws
one subplot with the density of the full dataset (black), the density of
the ensemble-disagreement cases BEFORE enrichment (red dash-dot) and AFTER
enrichment (darkorange dashed), so the reduction of disagreement can be
compared.

Basic usage:
    cd Figures/12
    python3 KDE_bothG_isoD_contrast_v2.py

Data: reads from the Datasets folder (Datasets/SH3), for each variable
`suffix` in `suffixes` at the top of the script (tab-separated):
    synthetic_cases_isoD_<suffix>.txt                          (design
                                                               variables)
    first_eval/models_output_bothG_isoD_<suffix>.txt           (ensemble
                                                               output, pre)
    second_eval/models_output_bothG_isoD_<suffix>.txt          (ensemble
                                                               output, post)
each containing the Mean/Std or Max_Votes columns. Missing files are
reported and skipped. `fraction_keep_20` controls how much of the unanimous
subset is kept in the density.

Note: Figures/S6 contains an identical copy of this script.
