Script: histogram.py
Plots the distribution of ensemble consensus votes (Max_Votes) over the
dataset: a bar chart (log-scale y-axis) of how many samples received each
number of votes from the ensemble.

Basic usage:
    cd Figures/7
    python3 histogram.py

Data: reads from the Datasets folder (Datasets/S1):
    models_output_bothG.txt   (ensemble output; needs the Max_Votes column)
(change the variable `file1` at the top of the script to point to another
dataset).
