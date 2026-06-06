import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def plot_heatmap(df:pd.DataFrame, title:str,corr:bool,annot:bool, method='pearson',cmap='YlOrRd',save=True):
    if corr==False:
        plt.figure(figsize=(14, 8))
        sns.heatmap(df, cmap=cmap, annot=annot, fmt='.2f')
        plt.tight_layout()
        plt.title(title)
        plt.show()
    else:
        plt.figure(figsize=(14, 8))
        sns.heatmap(df.corr(method=method), cmap=cmap, annot=annot, fmt='.2f')
        plt.tight_layout()
        plt.title(title)
        plt.show()