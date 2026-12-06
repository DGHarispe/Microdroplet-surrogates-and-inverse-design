Script: PCA_3D.py
Projects the synthetic dataset into 3 principal components (PCA on
standardized features) and draws an interactive 3D scatter where color
encodes the consensus class of the 20-NN ensemble (Dripping = blue, Widening
Jet = green, Narrowing Jet = red) and its intensity/size encodes the
confidence (Max_Votes out of 20).

Basic usage:
    cd Figures/S1
    python3 PCA_3D.py

Data: reads from the Datasets folder (Datasets/S1), the tab-separated files:
    synthetic_cases_1.txt      (feature columns of each synthetic case,
                                df_syn)
    models_output_bothG.txt    (Max_Votes and Consensus_Class per case,
                                df_out)
both merged on the "Case" column. The flag `improve_visuals` (default
False) makes unanimously voted samples less visible.