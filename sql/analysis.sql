-- Business questions answered with SQL.
-- Each query starts with a "-- name:" line; src/step5_run_analysis.py runs them in order
-- and saves each result to outputs/<name>.csv.
-- Works on MySQL 8 / MariaDB 10.5+ and SQLite 3.25+ (CTEs and window functions).


-- name: q01_overview
-- Q1. How big is the cleaned dataset?
SELECT
    COUNT(*)                          AS reviews,
    COUNT(DISTINCT category_id)       AS categories,
    ROUND(100.0 * AVG(label), 1)      AS positive_pct,
    ROUND(AVG(review_length), 1)      AS avg_length_chars
FROM reviews;


-- name: q02_category_mix
-- Q2. How many reviews does each category have, and what share is positive?
--     (A positive share of exactly 50% means the dataset was balanced on purpose.)
SELECT
    c.name_en                                                AS category,
    c.category_group,
    COUNT(*)                                                 AS reviews,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)       AS share_of_all_pct,
    ROUND(100.0 * AVG(r.label), 1)                           AS positive_pct
FROM reviews r
JOIN categories c ON c.category_id = r.category_id
GROUP BY c.name_en, c.category_group
ORDER BY reviews DESC, category;


-- name: q03_length_by_sentiment
-- Q3. Do unhappy customers write longer reviews than happy ones?
SELECT
    c.name_en                                                                AS category,
    ROUND(AVG(CASE WHEN r.label = 0 THEN r.review_length END), 1)            AS avg_len_negative,
    ROUND(AVG(CASE WHEN r.label = 1 THEN r.review_length END), 1)            AS avg_len_positive,
    ROUND(AVG(CASE WHEN r.label = 0 THEN r.review_length END)
        / AVG(CASE WHEN r.label = 1 THEN r.review_length END), 2)            AS neg_to_pos_ratio
FROM reviews r
JOIN categories c ON c.category_id = r.category_id
GROUP BY c.name_en
ORDER BY neg_to_pos_ratio DESC;


-- name: q04_length_buckets
-- Q4. How does review length relate to sentiment across all categories?
SELECT
    CASE
        WHEN review_length <= 10  THEN '01-10'
        WHEN review_length <= 30  THEN '11-30'
        WHEN review_length <= 60  THEN '31-60'
        WHEN review_length <= 120 THEN '61-120'
        ELSE '121+'
    END                                AS length_bucket,
    COUNT(*)                           AS reviews,
    ROUND(100.0 * AVG(label), 1)       AS positive_pct
FROM reviews
GROUP BY length_bucket
ORDER BY MIN(review_length);


-- name: q05_noise_profile
-- Q5. How noisy is the text in each category?
SELECT
    c.name_en                                           AS category,
    ROUND(100.0 * AVG(r.has_repeated_punct), 1)         AS repeated_punct_pct,
    ROUND(100.0 * AVG(r.has_repeated_chars), 1)         AS repeated_chars_pct,
    ROUND(100.0 * AVG(r.has_fullwidth_alnum), 1)        AS fullwidth_alnum_pct,
    ROUND(100.0 * AVG(r.is_short), 1)                   AS short_review_pct
FROM reviews r
JOIN categories c ON c.category_id = r.category_id
GROUP BY c.name_en
ORDER BY repeated_punct_pct DESC;


-- name: q06_theme_rates
-- Q6. For every category and complaint theme: what share of negative and of positive
--     reviews mention it? lift_pp = negative share minus positive share (percentage points).
WITH totals AS (
    SELECT category_id,
           SUM(CASE WHEN label = 0 THEN 1 ELSE 0 END) AS neg_total,
           SUM(CASE WHEN label = 1 THEN 1 ELSE 0 END) AS pos_total
    FROM reviews
    GROUP BY category_id
),
hits AS (
    SELECT r.category_id, rt.theme_id,
           SUM(CASE WHEN r.label = 0 THEN 1 ELSE 0 END) AS neg_hits,
           SUM(CASE WHEN r.label = 1 THEN 1 ELSE 0 END) AS pos_hits
    FROM review_themes rt
    JOIN reviews r ON r.review_id = rt.review_id
    GROUP BY r.category_id, rt.theme_id
)
SELECT
    c.name_en                                                         AS category,
    t.theme_en                                                        AS theme,
    ROUND(100.0 * COALESCE(h.neg_hits, 0) / tot.neg_total, 1)          AS neg_mention_pct,
    ROUND(100.0 * COALESCE(h.pos_hits, 0) / tot.pos_total, 1)          AS pos_mention_pct,
    ROUND(100.0 * COALESCE(h.neg_hits, 0) / tot.neg_total
        - 100.0 * COALESCE(h.pos_hits, 0) / tot.pos_total, 1)          AS lift_pp
FROM categories c
CROSS JOIN themes t
JOIN totals tot ON tot.category_id = c.category_id
LEFT JOIN hits h ON h.category_id = c.category_id AND h.theme_id = t.theme_id
ORDER BY c.category_id, t.theme_id;


-- name: q07_top_complaint_drivers
-- Q7. What are the two biggest complaint drivers in each category?
--     A driver is a theme that negative reviews mention far more often than positive ones.
WITH totals AS (
    SELECT category_id,
           SUM(CASE WHEN label = 0 THEN 1 ELSE 0 END) AS neg_total,
           SUM(CASE WHEN label = 1 THEN 1 ELSE 0 END) AS pos_total
    FROM reviews
    GROUP BY category_id
),
rates AS (
    SELECT r.category_id, rt.theme_id,
           100.0 * SUM(CASE WHEN r.label = 0 THEN 1 ELSE 0 END) / MAX(tot.neg_total) AS neg_pct,
           100.0 * SUM(CASE WHEN r.label = 1 THEN 1 ELSE 0 END) / MAX(tot.pos_total) AS pos_pct
    FROM review_themes rt
    JOIN reviews r  ON r.review_id = rt.review_id
    JOIN totals tot ON tot.category_id = r.category_id
    GROUP BY r.category_id, rt.theme_id
),
ranked AS (
    SELECT category_id, theme_id, neg_pct, pos_pct,
           ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY neg_pct - pos_pct DESC, theme_id) AS driver_rank
    FROM rates
    WHERE neg_pct >= 5            -- mentioned by at least 5% of negative reviews
      AND neg_pct > pos_pct       -- and more common in negative than positive reviews
)
SELECT
    c.name_en                          AS category,
    k.driver_rank,
    t.theme_en                         AS theme,
    ROUND(k.neg_pct, 1)                AS neg_mention_pct,
    ROUND(k.pos_pct, 1)                AS pos_mention_pct,
    ROUND(k.neg_pct - k.pos_pct, 1)    AS lift_pp
FROM ranked k
JOIN categories c ON c.category_id = k.category_id
JOIN themes t     ON t.theme_id = k.theme_id
WHERE k.driver_rank <= 2
ORDER BY c.category_id, k.driver_rank;


-- name: q08_negative_keywords
-- Q8. Which words are most typical of negative reviews in each category?
--     gap_pp = share of negative reviews using the word minus share of positive reviews.
WITH totals AS (
    SELECT category_id,
           SUM(CASE WHEN label = 0 THEN 1 ELSE 0 END) AS neg_total,
           SUM(CASE WHEN label = 1 THEN 1 ELSE 0 END) AS pos_total
    FROM reviews
    GROUP BY category_id
),
word_counts AS (
    SELECT r.category_id, tk.word,
           SUM(CASE WHEN r.label = 0 THEN 1 ELSE 0 END) AS neg_docs,
           SUM(CASE WHEN r.label = 1 THEN 1 ELSE 0 END) AS pos_docs
    FROM review_tokens tk
    JOIN reviews r ON r.review_id = tk.review_id
    GROUP BY r.category_id, tk.word
),
ranked AS (
    SELECT w.category_id, w.word, w.neg_docs,
           100.0 * w.neg_docs / tot.neg_total AS neg_pct,
           100.0 * w.pos_docs / tot.pos_total AS pos_pct,
           ROW_NUMBER() OVER (
               PARTITION BY w.category_id
               ORDER BY 100.0 * w.neg_docs / tot.neg_total
                      - 100.0 * w.pos_docs / tot.pos_total DESC, w.word
           ) AS word_rank
    FROM word_counts w
    JOIN totals tot ON tot.category_id = w.category_id
    WHERE w.neg_docs >= 10
)
SELECT
    c.name_en                          AS category,
    k.word_rank,
    k.word,
    k.neg_docs,
    ROUND(k.neg_pct, 1)                AS neg_pct,
    ROUND(k.pos_pct, 1)                AS pos_pct,
    ROUND(k.neg_pct - k.pos_pct, 1)    AS gap_pp
FROM ranked k
JOIN categories c ON c.category_id = k.category_id
WHERE k.word_rank <= 10
ORDER BY c.category_id, k.word_rank;


-- name: q09_positive_keywords
-- Q9. Which words are most typical of positive reviews in each category (what customers value)?
WITH totals AS (
    SELECT category_id,
           SUM(CASE WHEN label = 0 THEN 1 ELSE 0 END) AS neg_total,
           SUM(CASE WHEN label = 1 THEN 1 ELSE 0 END) AS pos_total
    FROM reviews
    GROUP BY category_id
),
word_counts AS (
    SELECT r.category_id, tk.word,
           SUM(CASE WHEN r.label = 0 THEN 1 ELSE 0 END) AS neg_docs,
           SUM(CASE WHEN r.label = 1 THEN 1 ELSE 0 END) AS pos_docs
    FROM review_tokens tk
    JOIN reviews r ON r.review_id = tk.review_id
    GROUP BY r.category_id, tk.word
),
ranked AS (
    SELECT w.category_id, w.word, w.pos_docs,
           100.0 * w.pos_docs / tot.pos_total AS pos_pct,
           100.0 * w.neg_docs / tot.neg_total AS neg_pct,
           ROW_NUMBER() OVER (
               PARTITION BY w.category_id
               ORDER BY 100.0 * w.pos_docs / tot.pos_total
                      - 100.0 * w.neg_docs / tot.neg_total DESC, w.word
           ) AS word_rank
    FROM word_counts w
    JOIN totals tot ON tot.category_id = w.category_id
    WHERE w.pos_docs >= 10
)
SELECT
    c.name_en                          AS category,
    k.word_rank,
    k.word,
    k.pos_docs,
    ROUND(k.pos_pct, 1)                AS pos_pct,
    ROUND(k.neg_pct, 1)                AS neg_pct,
    ROUND(k.pos_pct - k.neg_pct, 1)    AS gap_pp
FROM ranked k
JOIN categories c ON c.category_id = k.category_id
WHERE k.word_rank <= 5
ORDER BY c.category_id, k.word_rank;


-- name: q10_group_summary
-- Q10. Rolled up to category groups: volume, length and how often reviews name a theme.
WITH themed AS (
    SELECT DISTINCT review_id FROM review_themes
)
SELECT
    c.category_group,
    COUNT(*)                                                              AS reviews,
    ROUND(AVG(r.review_length), 1)                                        AS avg_length_chars,
    ROUND(100.0 * AVG(CASE WHEN th.review_id IS NOT NULL THEN 1 ELSE 0 END), 1)
                                                                          AS mentions_theme_pct
FROM reviews r
JOIN categories c   ON c.category_id = r.category_id
LEFT JOIN themed th ON th.review_id = r.review_id
GROUP BY c.category_group
ORDER BY reviews DESC;
