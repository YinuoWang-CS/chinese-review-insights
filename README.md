# Chinese E-commerce Review Insights

What makes customers write a negative review? This project cleans **62,742 Chinese product reviews** in 10 categories, loads them into a relational database, answers 10 business questions with SQL, and turns the results into recommendations.

**Tools:** Python (pandas, jieba), SQL (SQLite / MySQL), Matplotlib, Tableau

**Interactive dashboard:** [View on Tableau Public](https://public.tableau.com/app/profile/wang.yinuo7564/viz/ChineseReviewInsights/Overview)

**Full findings:** [reports/insights.md](reports/insights.md)

## Key findings

| # | Finding |
| --- | --- |
| 1 | 7 of 10 categories are split exactly 50/50, so the data was balanced on purpose; the analysis compares negative with positive reviews **within** each category. |
| 2 | Tablet buyers complain about after-sales service: 22.9% of negative reviews mention it vs 4.3% of positive ones (+18.6 pp). |
| 3 | Water-heater complaints centre on hidden installation fees (price +29.0 pp, installation +23.0 pp). |
| 4 | Dragon fruit appears in 9.5% of negative fruit reviews but only 0.2% of positive ones. |
| 5 | 72% of reviews with 10 characters or fewer are negative, a quick alert signal. |

![Complaint drivers by category](figures/fig2_complaint_heatmap.png)

![Words that mark a negative review](figures/fig3_negative_keywords.png)

## Pipeline

```
raw CSV ──► clean & flag noise ──► jieba words + complaint themes ──► SQL database ──► 10 SQL queries ──► charts + report
 step 1          step 2                      step 3                     step 4            step 5            step 6
```

| Step | File | What it does |
| --- | --- | --- |
| 1 | `src/step1_download.py` | Downloads the public dataset (4 MB) |
| 2 | `src/step2_clean.py` | Normalises text, removes duplicates and conflicting labels, flags noise (repeated punctuation, full-width characters, very short reviews) |
| 3 | `src/step3_text_features.py` | Splits reviews into words with jieba and tags 13 complaint themes by keyword |
| 4 | `src/step4_build_db.py` | Creates 5 tables from `sql/schema.sql` and loads the data |
| 5 | `src/step5_run_analysis.py` | Runs every query in `sql/analysis.sql` and saves the results to `outputs/` |
| 6 | `src/step6_make_charts.py` | Draws the figures and exports CSV files for a Tableau dashboard |

**Cleaning funnel:** 62,774 raw reviews → 62,742 clean (1 empty, 22 duplicates, 2 conflicting labels, 7 with no content).

## Database

```
categories (category_id PK, name_zh, name_en, category_group)
reviews    (review_id PK, category_id FK, label, review_text, review_length, noise flags)
themes     (theme_id PK, theme_en, theme_zh)
review_themes (review_id FK, theme_id FK)      -- which themes each review mentions
review_tokens (review_id FK, word)             -- distinct words in each review
```

## SQL highlights

The 10 questions in [`sql/analysis.sql`](sql/analysis.sql) use joins, conditional aggregation, CTEs and window functions. Example: the top two complaint drivers per category.

```sql
ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY neg_pct - pos_pct DESC, theme_id) AS driver_rank
```

All queries were tested on SQLite 3 and MariaDB 10.11 and give the same results (word rankings may swap only at exact ties).

## How to run

```bash
pip install -r requirements.txt
python run_all.py
```

On macOS, use `pip3` and `python3`. The whole pipeline takes under a minute.

To use MySQL instead of SQLite, create an empty database with `utf8mb4`, then set `MYSQL_URL` before running:

```bash
export MYSQL_URL="mysql://user:password@localhost:3306/reviews"
python run_all.py
```

## Limitations

- The labels are balanced by design, and there are no dates, ratings or product IDs, so true satisfaction rates and trends cannot be measured.
- Themes are matched by keywords, so negation ("没有质量问题") still counts as a mention; comparing negative with positive reviews reduces but does not remove this bias.
- Water heaters (571 reviews, 100 negative) is a small sample.

## Data

[online_shopping_10_cats](https://github.com/SophonPlus/ChineseNlpCorpus/tree/master/datasets/online_shopping_10_cats) from the ChineseNlpCorpus collection on GitHub. The raw data is downloaded by step 1 and not stored in this repository.
