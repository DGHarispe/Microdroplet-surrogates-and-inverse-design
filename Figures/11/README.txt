Script: plotSynthTrainingCases_twoSources_edited_diffColor.py
Scatter plot (Ca_out vs W_in, log-log) comparing, on the operating map, the
high-uncertainty synthetic cases (green) against two sets of selected
interpolated combinations added to the dataset: Dripping regime (red) and
Widening Jet regime (blue). The regime-boundary lines are drawn.

Basic usage:
    cd Figures/11
    python3 plotSynthTrainingCases_twoSources_edited_diffColor.py

Data: the Datasets folder is not accessed here; the script reads the three
tab-separated files that live in this same folder:
    high_uncertainty_cases_bothG.txt  (green points)
    DrippingCases.txt                  (red points)
    WJetCases.txt                      (blue points)
All three files must have the columns C_out and W_in (headers on the first
line).