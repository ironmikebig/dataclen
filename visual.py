import matplotlib.pyplot as plt
import seaborn as sns


#krahason te gjitha te dhenat e kolonave para dhe pas
def compare_before_after(df_before, df_after):
    numeric_cols = df_before.select_dtypes("number").columns

    if len(numeric_cols) == 0:
        return

    for col in numeric_cols:
        plt.figure(figsize=(10, 4))

        plt.subplot(1, 2, 1)
        sns.histplot(df_before[col], kde=True)
        plt.title(f"Para pastrimit – {col}")

        plt.subplot(1, 2, 2)
        sns.histplot(df_after[col], kde=True)
        plt.title(f"Pas pastrimit – {col}")

        plt.tight_layout()
        plt.show()