import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import os

from clen import (
    remove_duplicates,
    remove_missing,
    clen_string,
    remove_outliers,
)
from visual import compare_before_after


class DataCleanerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Clenr")

        self.df_original = None
        self.df_cleaned = None

        #Krijojme listen e zbrazet per raportet
        self.report = {}


        #checkbox default values per pastrimin e te dhenave
        self.var_duplicates = tk.BooleanVar(value=True)
        self.var_missing = tk.BooleanVar(value=True)
        self.var_strings = tk.BooleanVar(value=False)
        self.var_outliers = tk.BooleanVar(value=False)

        file_frame = tk.Frame(root)
        file_frame.pack(pady=5, fill="x")

        #zgjedhja dhe upload e file
        tk.Button(file_frame, text="Browse File", command=self.load_file).pack(side="left")

        self.file_path_var = tk.StringVar()
        self.file_entry = tk.Entry(file_frame, textvariable=self.file_path_var, width=50, state="readonly")
        self.file_entry.pack(side="left", padx=5)

        #checkboxat per pastrimin e te dhenave
        tk.Checkbutton(root, text="Remove Duplicates", variable=self.var_duplicates).pack(anchor="w")
        tk.Checkbutton(root, text="Remove Missing Values", variable=self.var_missing).pack(anchor="w")
        tk.Checkbutton(root, text="Clen Strings", variable=self.var_strings).pack(anchor="w")
        tk.Checkbutton(root, text="Remove Outliers", variable=self.var_outliers).pack(anchor="w")

        #butonat per funksionet
        tk.Button(root, text="Run Clening", command=self.run_cleaning).pack(pady=5)
        tk.Button(root, text="Compare Before / After", command=self.compare).pack(pady=5)
        tk.Button(root, text="Save Clend File", command=self.save_file).pack(pady=5)

        self.report_box = tk.Text(root, width=60, height=15)
        self.report_box.pack()


    #ngarkimi i fileve exel ose csv
    def load_file(self):
        path = filedialog.askopenfilename(
        filetypes=[
            ("Excel files", "*.xlsx"),
            ("CSV files", "*.csv"),
            ]
        )

        if not path:
            return

        try:
            if path.endswith(".csv"):
                self.df_original = pd.read_csv(path)
            else:
                self.df_original = pd.read_excel(path)

            self.df_cleaned = self.df_original.copy()
            self.file_path_var.set(path)

            messagebox.showinfo("Loaded", "File loaded successfully")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file:\n{e}")


    #funksioni kryesor i pastrimit te dhenave
    def run_cleaning(self):
        if self.df_original is None:
            messagebox.showerror("Error", "No file loaded")
            return

        self.df_cleaned = self.df_original.copy()
        self.report = {}

        if self.var_duplicates.get():
            self.df_cleaned = remove_duplicates(self.df_cleaned, self.report)

        if self.var_missing.get():
            self.df_cleaned = remove_missing(self.df_cleaned, self.report)

        if self.var_strings.get():
            self.df_cleaned = clen_string(self.df_cleaned, self.report)

        if self.var_outliers.get():
            self.df_cleaned = remove_outliers(self.df_cleaned, self.report)

        self.report_box.delete("1.0", tk.END)
        for k, v in self.report.items():
            self.report_box.insert(tk.END, f"{k}: {v}\n")

        messagebox.showinfo("Done", "Clening completed")


    #kontrollimi i te dhenave para dhe pas pastrimit
    def compare(self):
        if self.df_original is None or self.df_cleaned is None:
            messagebox.showerror("Error", "Run cleaning first")
            return

        compare_before_after(self.df_original, self.df_cleaned)

    #ruajtja e file si exel apo csv file
    def save_file(self):
        if self.df_cleaned is None:
            messagebox.showerror("Error", "Nothing to save")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[
                ("Excel files", "*.xlsx"),
                ("CSV files", "*.csv"),
            ]
        )

        if not path:
            return

        try:
            if path.endswith(".csv"):
                self.df_cleaned.to_csv(path, index=False)
            else:
                self.df_cleaned.to_excel(path, index=False)

            messagebox.showinfo("Saved", "File saved successfully")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file:\n{e}")