import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import scipy.stats as stats

def verif_dist_normal(df:pd.DataFrame, indicateurs):
    """
    Permet de tracer des histogrammes pour vérifier la distribution des données.
    Le Q-Q Plot sert à évaluer la pertinence de l'ajustement de la distribution à un modèle théorique.
    """
    
    fig, axes = plt.subplots(len(indicateurs), 2, 
                              figsize=(12, 4*len(indicateurs)))
    
    for i, indicator in enumerate(indicateurs):
        data = df[indicator].dropna()
        
        # Histogramme + courbe normale
        sns.histplot(data, kde=True, stat='density',ax=axes[i, 0])
        #axes[i, 0].hist(data, bins=20, edgecolor='black', density=True)
        axes[i, 0].set_title(f'Histogramme — {indicator}')
        
        # Q-Q plot
        stats.probplot(data, plot=axes[i, 1])
        axes[i, 1].set_title(f'Q-Q Plot — {indicator}')
    
    plt.tight_layout()
    plt.show()

def test_shapiro_wilk(df:pd.DataFrame, indicateurs):
    """
    le test de Shapiro–Wilk teste l'hypothèse nulle selon laquelle un échantillon est issu d'une population normalement distribuée.
    
    """
    from scipy.stats import shapiro, normaltest
    
    for indicator in indicateurs:
        data = df[indicator].dropna()
        
        # Shapiro-Wilk 
        stat, p = shapiro(data)
        print(f"{indicator}")
        print(f"  Shapiro-Wilk : p={p:.4f} → {'NON normal' if p < 0.05 else 'Normal'}")