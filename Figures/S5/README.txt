Script: plotC_outW_in_NoColor.py
Scatter plot (Ca_out vs W_in, log-log) of the experimental/added cases used
for dataset enrichment, grouped by regime: Dripping (blue), Narrowing Jet
(green) and Widening Jet (orange), with the regime-boundary lines drawn.

Basic usage:
    cd Figures/S5
    python3 plotC_outW_in_NoColor.py

Data: the Datasets folder is not accessed here; the script reads the three
whitespace-separated files in this same folder:
    Dripping_segundoBatch.txt
    NJetCases_tercerBatch.txt
    WJetCases_segundoBatch.txt
Each file's first line must be a header containing the columns C_out and
W_in. The file list and colors/labels can be adjusted via `files`,
`colors` and `labels` at the top.