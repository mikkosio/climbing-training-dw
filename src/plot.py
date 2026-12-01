import os
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

from db import engine

load_dotenv()
sns.set_theme(style="whitegrid", context="notebook")

BASE_DIR = Path(__file__).resolve().parent.parent
QUERIES_DIR = BASE_DIR / "sql" / "queries"
CHARTS_DIR = BASE_DIR / "charts"
CHARTS_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------
# 1. Stacked Bar: Climbing vs. Training Hours by Grade Band
# ---------------------------------------------------------
q1 = (QUERIES_DIR / "01_climbing_vs_training_hours.sql").read_text(encoding="utf-8")
df1 = pd.read_sql(q1, engine)

fig, ax = plt.subplots(figsize=(8, 5))

# add climbing hours bars
ax.bar(df1["grade_band"], df1["avg_climbing_hours"], label="Climbing Hours / wk", color="#4C72B0")
# stack training hour bars
ax.bar(
    df1["grade_band"], df1["avg_training_hours"],
    bottom=df1["avg_climbing_hours"], label="Training Hours / wk", color="#DD8452"
)
# add helper text on each bar
for i, row in df1.iterrows():
    total = row["avg_climbing_hours"] + row["avg_training_hours"]
    ax.text(i, total + 0.25, f"{total:.1f}h\n({row['training_pct_of_total']}% train)", ha="center", fontsize=9)

ax.set_title("Weekly Climbing vs. Off-Wall Training Hours by Grade Band", fontweight="bold")
ax.set_ylabel("Average Hours per Week")
ax.set_ylim(0, df1["avg_climbing_hours"].max() + df1["avg_training_hours"].max() + 2.5)
ax.legend()

plt.tight_layout()
plt.savefig(CHARTS_DIR / "q1_hours_by_grade.png", dpi=300)
plt.close()


# ---------------------------------------------------------
# 2. Heatmap: Hangboard Frequency x Training Hours
# ---------------------------------------------------------
q2 = (QUERIES_DIR / "02_hangboard_training_volume_cube.sql").read_text(encoding="utf-8")
df2 = pd.read_sql(q2, engine)

# exclude CUBE summary rows/columns
df2 = df2[(df2["hangboard_band"] != "All Hb bands") & (df2["training_hours_band"] != "All Th bands")]

# preserve order of bands
hb_order = [b for b in df2["hangboard_band"].unique()]
th_order = [b for b in df2["training_hours_band"].unique()]

# reformat df into v_grade and climber_count grids
val_grid = df2.pivot(
    index="hangboard_band",
    columns="training_hours_band",
    values="avg_v_grade"
).reindex(index=hb_order, columns=th_order)
cnt_grid = df2.pivot(
    index="hangboard_band",
    columns="training_hours_band",
    values="climber_count"
).reindex(index=hb_order, columns=th_order)

# Combine V-grade and sample size into custom text labels per cell
annot_grid = val_grid.copy().astype(object)
for r in val_grid.index:
    for c in val_grid.columns:
        val = val_grid.loc[r, c]
        cnt = cnt_grid.loc[r, c]
        annot_grid.loc[r, c] = "N/A" if pd.isna(val) else f"V{val:.2f}\n(n={int(cnt)})"

# plot heatmap
fig, ax = plt.subplots(figsize=(8, 5))
sns.heatmap(val_grid, annot=annot_grid, fmt="", cmap="YlGnBu", linewidths=1, linecolor="white", cbar_kws={"label": "Mean Consistent Send V-Grade"}, ax=ax)

ax.set_title("Mean Consistent Send V-Grade: Hangboard Frequency vs. Training Hours", fontsize=12, fontweight="bold", pad=12)
ax.set_xlabel("Weekly Training Hours Band", fontsize=12)
ax.set_ylabel("Hangboard Frequency Band", fontsize=12)
ax.tick_params(axis="y", rotation=0)

plt.tight_layout()
Path("charts").mkdir(exist_ok=True)
plt.savefig(CHARTS_DIR / "q2_hangboard_training_heatmap.png", dpi=300)
plt.close()


# ---------------------------------------------------------
# 3. Grouped Horizontal Bar: Key Training Methods (V0-V3 vs V4-V6 vs V7-V9)
# ---------------------------------------------------------
q3 = (QUERIES_DIR / "03_training_methods_by_grade.sql").read_text(encoding="utf-8")
df3 = pd.read_sql(q3, engine)

grade_cols = ["v0-v3_pct", "v4-v6_pct", "v7-v9_pct", "v10+_pct"]
grade_labels = ["V0-V3", "V4-V6", "V7-V9", "V10+"]
categories = df3["method_category"].unique()

fig, axes = plt.subplots(2, 2, figsize=(16, 9))
axes = axes.flatten()

for ax, category in zip(axes, categories):
    # filter only for current category, rename each row's index to its method, and take only grade columns
    sub = df3[df3["method_category"] == category].set_index("method_name")[grade_cols]
    # make labels with each value in sub and add % sign
    annot_labels = sub.map(lambda x: f"{x:.1f}%")
    # plot heatmap
    sns.heatmap(
        sub,
        annot=annot_labels,
        fmt="",
        cmap="YlGnBu",
        vmin=0,
        vmax=100,
        cbar=False,
        xticklabels=grade_labels,
        ax=ax,
    )
    ax.set_title(category, fontsize=12, fontweight="bold")
    ax.set_ylabel("")

fig.suptitle("Training Methods Across Grade Bands", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q3_training_methods.png", dpi=300)
plt.close()


# ---------------------------------------------------------
# 4. 100% Stacked Bar: Climbing Experience Distribution
# ---------------------------------------------------------
q4 = (QUERIES_DIR / "04_experience_by_grade.sql").read_text(encoding="utf-8")
df4 = pd.read_sql(q4, engine)

# transpose df so bars are plotted by YoE
df4 = df4.set_index("experience_band").T
# rename experience bands to more readable names
df4.index = ["V0-V3", "V4-V6", "V7-V9", "V10+"]

# plot stacked bars
ax = df4.plot(kind="bar", stacked=True, figsize=(8, 5), colormap="viridis", width=0.65)

ax.set_title("Climbing Experience Distribution by Grade Band", fontweight="bold")
ax.set_ylabel("Share of Climbers (%)")
ax.set_xlabel("Consistent Send Grade Band")
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.set_ylim(0, 105)
ax.legend(title="Experience", bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()
plt.savefig(CHARTS_DIR / "q4_experience_distribution.png", dpi=300)
plt.close()

print(f"Saved all 4 charts to {CHARTS_DIR}/")
