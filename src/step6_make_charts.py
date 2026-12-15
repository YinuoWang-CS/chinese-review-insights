"""Step 6: draw the report figures from outputs/*.csv and export Tableau-ready files."""

import shutil
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

# Colours: one categorical blue, a blue <-> red diverging scale with a grey midpoint.
BLUE = "#257de0"
GREY = "#9c9c9c"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
DIVERGING = LinearSegmentedColormap.from_list(
    "praise_complaint", ["#1757ac", "#84b9f3", "#efefef", "#f28b8b", "#c0292a"])


def setup_fonts():
    """Use a font that can draw Chinese characters if one is installed."""
    for name in ["Noto Sans CJK SC", "PingFang SC", "Heiti SC", "Microsoft YaHei", "SimHei"]:
        if any(name == f.name for f in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = name
            break
    plt.rcParams.update({
        "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2, "xtick.color": TEXT_2,
        "ytick.color": TEXT_2, "axes.spines.top": False, "axes.spines.right": False,
        "font.size": 10, "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.titlepad": 24, "figure.dpi": 150,
    })


def save(fig, name):
    fig.savefig(config.FIGURE_DIR / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  figures/{name}")


def fig_sampling_check():
    data = pd.read_csv(config.OUTPUT_DIR / "q02_category_mix.csv").sort_values("positive_pct")
    fig, ax = plt.subplots(figsize=(7, 4))
    y = np.arange(len(data))
    ax.axvline(50, color=GREY, linewidth=1, linestyle="--", zorder=1)
    ax.hlines(y, 50, data["positive_pct"], color=BLUE, linewidth=2, zorder=2)
    ax.scatter(data["positive_pct"], y, s=55, color=BLUE, edgecolor="white",
               linewidth=2, zorder=3)
    for yi, (pct, n) in enumerate(zip(data["positive_pct"], data["reviews"])):
        ax.text(max(pct, 50) + 1.2, yi, f"{pct:.1f}%  (n = {n:,})", va="center", color=TEXT, fontsize=9)
    ax.set_yticks(y, data["category"])
    ax.set_xlim(40, 100)
    ax.set_xlabel("Positive reviews (%)")
    ax.set_title("7 of 10 categories are split 50/50")
    ax.text(0, 1.02, "The dataset was balanced on purpose, so positive share does not "
            "measure satisfaction", transform=ax.transAxes, color=TEXT_2, fontsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    save(fig, "fig1_sampling_check.png")


def fig_complaint_heatmap():
    data = pd.read_csv(config.OUTPUT_DIR / "q06_theme_rates.csv")
    table = data.pivot(index="category", columns="theme", values="lift_pp")
    order_rows = pd.read_csv(config.OUTPUT_DIR / "q02_category_mix.csv")["category"]
    table = table.loc[order_rows]
    table = table[table.abs().max().sort_values(ascending=False).index]

    fig, ax = plt.subplots(figsize=(11, 5.2))
    norm = TwoSlopeNorm(vmin=-30, vcenter=0, vmax=30)
    image = ax.imshow(table.clip(-30, 30).values, cmap=DIVERGING, norm=norm, aspect="auto")
    ax.set_xticks(range(table.shape[1]), table.columns, rotation=35, ha="right")
    ax.set_yticks(range(table.shape[0]), table.index)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks(np.arange(table.shape[1] + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(table.shape[0] + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            value = table.iat[i, j]
            if abs(value) >= 5:
                ax.text(j, i, f"{value:+.0f}", ha="center", va="center", fontsize=8.5,
                        color="white" if abs(value) >= 20 else TEXT)
    bar = fig.colorbar(image, ax=ax, fraction=0.025, pad=0.02)
    bar.set_label("Negative minus positive mention rate (pp)", color=TEXT_2)
    bar.outline.set_visible(False)
    ax.set_title("What separates negative from positive reviews in each category")
    ax.text(0, 1.02, "Red = mentioned more in negative reviews (complaint driver); "
            "blue = mentioned more in positive reviews (strength). Labels shown for |value| >= 5.",
            transform=ax.transAxes, color=TEXT_2, fontsize=9)
    save(fig, "fig2_complaint_heatmap.png")


def fig_negative_keywords():
    data = pd.read_csv(config.OUTPUT_DIR / "q08_negative_keywords.csv")
    picks = ["Tablets", "Phones", "Water heaters", "Mengniu dairy", "Shampoo", "Hotels"]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6), sharex=True)
    for ax, category in zip(axes.flat, picks):
        rows = data[data["category"] == category].nsmallest(5, "word_rank").iloc[::-1]
        ax.barh(rows["word"], rows["gap_pp"], color=BLUE, height=0.6)
        for y, (gap, n) in enumerate(zip(rows["gap_pp"], rows["neg_docs"])):
            ax.text(gap + 0.4, y, f"+{gap:.1f}", va="center", fontsize=8.5, color=TEXT)
        ax.set_title(category, fontsize=11)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0, labelsize=10.5)
    fig.supxlabel("Share of negative reviews using the word minus share of positive reviews (pp)",
                  color=TEXT_2, fontsize=9.5)
    fig.suptitle("Words that mark a negative review", x=0.01, ha="left",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    save(fig, "fig3_negative_keywords.png")


def fig_length_buckets():
    data = pd.read_csv(config.OUTPUT_DIR / "q04_length_buckets.csv")
    fig, ax = plt.subplots(figsize=(7, 3.8))
    x = np.arange(len(data))
    ax.bar(x, data["positive_pct"], color=BLUE, width=0.6)
    ax.axhline(50, color=GREY, linewidth=1, linestyle="--")
    for xi, (pct, n) in enumerate(zip(data["positive_pct"], data["reviews"])):
        ax.text(xi, pct + 1.5, f"{pct:.0f}%", ha="center", color=TEXT, fontsize=10)
        ax.text(xi, 3, f"n = {n:,}", ha="center", color="white", fontsize=8)
    ax.set_xticks(x, [f"{b} chars" for b in data["length_bucket"]])
    ax.set_ylim(0, 75)
    ax.set_ylabel("Positive reviews (%)")
    ax.set_title("Very short reviews are mostly negative")
    ax.text(0, 1.02, "72% of reviews with 10 characters or fewer are negative",
            transform=ax.transAxes, color=TEXT_2, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    save(fig, "fig4_length_vs_sentiment.png")


def export_for_tableau():
    """Copy the query results and a slim review-level table for building a Tableau dashboard."""
    config.DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    for name in ["q02_category_mix", "q06_theme_rates", "q07_top_complaint_drivers",
                 "q08_negative_keywords", "q09_positive_keywords"]:
        shutil.copy(config.OUTPUT_DIR / f"{name}.csv", config.DASHBOARD_DIR / f"{name}.csv")

    reviews = pd.read_csv(config.CLEAN_CSV)
    names = {cid: (en, group) for _, (cid, en, group) in config.CATEGORIES.items()}
    reviews["category"] = reviews["category_id"].map(lambda c: names[c][0])
    reviews["category_group"] = reviews["category_id"].map(lambda c: names[c][1])
    reviews["sentiment"] = reviews["label"].map({1: "Positive", 0: "Negative"})
    themes = pd.read_csv(config.PROCESSED_DIR / "review_themes.csv")
    theme_names = {tid: en for tid, (en, _, _) in config.THEMES.items()}
    themes["theme"] = themes["theme_id"].map(theme_names)
    theme_list = themes.groupby("review_id")["theme"].apply(", ".join)
    reviews["themes"] = reviews["review_id"].map(theme_list).fillna("")
    columns = ["review_id", "category", "category_group", "sentiment", "review_length",
               "themes", "review_text"]
    reviews[columns].to_csv(config.DASHBOARD_DIR / "reviews_for_tableau.csv",
                            index=False, encoding="utf-8-sig")
    print("  dashboard_data/ (6 CSV files for Tableau)")


def main():
    config.FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    setup_fonts()
    fig_sampling_check()
    fig_complaint_heatmap()
    fig_negative_keywords()
    fig_length_buckets()
    export_for_tableau()


if __name__ == "__main__":
    main()
