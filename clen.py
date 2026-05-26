import pandas as pd
import numpy as np

#fshin te dhenat e dyfishta
def remove_duplicates(df, report):
    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_removed"] = before - len(df)
    return df


#fshin rreshtat me te dhena mangu
def remove_missing(df, report):
    rows_before = len(df)
    missing_before = df.isna().sum().sum()

    df = df.dropna()

    report["rows_removed_missing"] = rows_before - len(df)
    report["missing_values_removed"] = missing_before
    return df

#ben normalizimin e stringave dhe krahasimin e tyre
def clen_string(df, report):
    changes = 0
    for col in df.select_dtypes(include="object"):
        before = df[col].copy()
        df[col] = df[col].str.strip().str.lower()
        changes += (before != df[col]).sum()

    report["string_changes"] = int(changes)
    return df


#fshin vlerat te cilat jane shume jasht normales duke krahasuar me mesatare
def remove_outliers(df, report):
    removed = 0
    for col in df.select_dtypes(include=np.number):
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1

        before = len(df)
        df = df[(df[col] >= Q1 - 1.5 * IQR) & (df[col] <= Q3 + 1.5 * IQR)]
        removed += before - len(df)

    report["outliers_removed"] = removed
    return df