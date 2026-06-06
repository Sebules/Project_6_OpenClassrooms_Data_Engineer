import pandas as pd

def detect_outliers_iqr(df):
    """
    Sert à détecter les outliers, grâce à l'écart interquartile. https://fr.wikipedia.org/wiki/%C3%89cart_interquartile
    
    """
    outliers = {}

    numeric_cols = df.select_dtypes(include='number').columns # ne prend en compte que les colonnes avec des chiffres

    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1

        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR

        mask = df[col].notna() & ((df[col] < lower) | (df[col] > upper)) # sert à identifier les valeurs qui sont au-dessous ou au-dessus des limites calculées.

        outliers[col] = df[mask]

    return outliers