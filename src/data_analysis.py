# data_analysis.py
# Minimal script: load, clean, analyze, save tables and plots.
from pathlib import Path
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np

# Paths relative to this script file
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "All_Diets.csv"
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_PLOTS = ROOT / "outputs" / "plots"
OUT_TABLES.mkdir(parents=True, exist_ok=True)
OUT_PLOTS.mkdir(parents=True, exist_ok=True)

# Load
df = pd.read_csv(DATA_PATH)

# Ensure numeric columns exist and normalize names for easy access
# Accept common variants by searching column names
def find_col(names):
    for n in names:
        for c in df.columns:
            if n.lower() in c.lower():
                return c
    return None

prot_col = find_col(["protein"])
carb_col = find_col(["carb"])
fat_col  = find_col(["fat"])

# Basic check
if not (prot_col and carb_col and fat_col):
    raise SystemExit("Could not detect Protein / Carbs / Fat columns in CSV.")

# Clean: convert to numeric and fill NA with column mean
for c in (prot_col, carb_col, fat_col):
    df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce")
means = df[[prot_col, carb_col, fat_col]].mean()
df[[prot_col, carb_col, fat_col]] = df[[prot_col, carb_col, fat_col]].fillna(means)

# New metrics
df["Protein_to_Carbs_ratio"] = df[prot_col] / df[carb_col].replace({0: np.nan})
df["Carbs_to_Fat_ratio"] = df[carb_col] / df[fat_col].replace({0: np.nan})

# 1) Average macros by diet
avg_macros = df.groupby("Diet_type")[[prot_col, carb_col, fat_col]].mean().round(2)
print("Average macronutrients by Diet_type:")
print(avg_macros)

# Save average table
avg_file = OUT_TABLES / "avg_macros.csv"
avg_macros.to_csv(avg_file)
print(f"Saved: {avg_file}")

# 2) Top 5 protein-rich recipes per diet
top5 = df.sort_values(by=prot_col, ascending=False).groupby("Diet_type").head(5).reset_index(drop=True)
print("\nTop 5 protein-rich recipes (sample):")
print(top5[["Diet_type", "Recipe_name", prot_col]].head(15))
top5_file = OUT_TABLES / "top5_protein_per_diet.csv"
top5.to_csv(top5_file, index=False)
print(f"Saved: {top5_file}")

# 3) Diet type with highest average protein
highest_avg = avg_macros[prot_col].idxmax()
print(f"\nDiet with highest average protein: {highest_avg}")

# 4) Most common cuisine per diet
common_cuisine = df.groupby("Diet_type")["Cuisine_type"].agg(lambda s: s.mode().iloc[0] if not s.mode().empty else "")
print("\nMost common cuisine per Diet_type:")
print(common_cuisine)
common_file = OUT_TABLES / "most_common_cuisines.csv"
common_cuisine.to_csv(common_file)
print(f"Saved: {common_file}")

# --- Visualizations (saved) ---
# Bar chart
avg_long = avg_macros.reset_index().melt(id_vars="Diet_type", var_name="Macro", value_name="Value")
plt.figure(figsize=(10,6))
sns.barplot(data=avg_long, x="Diet_type", y="Value", hue="Macro")
plt.xticks(rotation=45, ha='right')
plt.title("Average Macronutrients by Diet Type")
plt.tight_layout()
barfile = OUT_PLOTS / "avg_macros_bar.png"
plt.savefig(barfile, dpi=150)
plt.close()
print(f"Saved: {barfile}")

# Heatmap
plt.figure(figsize=(8, max(4, len(avg_macros)*0.35)))
sns.heatmap(avg_macros, annot=True, fmt=".2f")
plt.title("Heatmap of Macronutrients by Diet Type")
plt.tight_layout()
heatfile = OUT_PLOTS / "avg_macros_heatmap.png"
plt.savefig(heatfile, dpi=150)
plt.close()
print(f"Saved: {heatfile}")

# Scatter for top5
plt.figure(figsize=(10,6))
sns.scatterplot(data=top5, x=carb_col, y=prot_col, hue="Cuisine_type", size=fat_col, alpha=0.8, legend='brief')
plt.title("Top 5 Protein-rich Recipes: Protein vs Carbs (size=Fat)")
plt.tight_layout()
scatterfile = OUT_PLOTS / "top5_scatter.png"
plt.savefig(scatterfile, dpi=150)
plt.close()
print(f"Saved: {scatterfile}")


print("\nDone.")
