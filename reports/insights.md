# What Drives Negative Reviews? Insights from 62,742 Chinese E-commerce Reviews

**Data:** 62,742 cleaned reviews in 10 product categories (public dataset *online_shopping_10_cats*). Each review has a category, a positive/negative label and its text.
**Method:** For each category, compare how often negative and positive reviews mention a complaint theme or a word. The gap, in percentage points (pp), shows what separates unhappy customers from happy ones.

## Key findings

1. **Positive share cannot measure satisfaction in this data.** 7 of 10 categories are split 50/50 between positive and negative reviews, so the dataset was balanced on purpose. All findings below therefore compare negative with positive reviews *within* a category, not categories with each other.

2. **Tablets and phones lose customers after the sale.** 22.9% of negative tablet reviews mention customer service, against 4.3% of positive ones (+18.6 pp). Price drops after purchase (降价, +5.5 pp) and returns (退货, +5.5 pp) are typical complaint words. For phones, product quality is the top driver (+17.8 pp), led by crashes (死机, +12.9 pp) and battery (电池, +8.5 pp).

3. **Water-heater complaints are about hidden installation costs.** Price & value (+29.0 pp) and installation (+23.0 pp) are the strongest drivers of any category; "installation fee" (安装费) is the top negative word (+16.4 pp). This is based on only 100 negative reviews, so treat it as a strong signal to verify, not a final number.

4. **Shampoo buyers worry about fakes and dandruff.** Scalp problems appear in 21.5% of negative reviews against 3.5% of positive ones (+18.0 pp); "fake goods" (假货) is the top negative word (+11.1 pp).

5. **One product drives fruit complaints, and Mengniu's problem is trust, not taste.** Dragon fruit (火龙果) appears in 9.5% of negative fruit reviews but only 0.2% of positive ones. For Mengniu dairy, brand-trust words such as "boycott" (抵制) appear in 18.4% of negative reviews against 1.2% of positive ones.

**Strengths to protect:** delivery is praised in fruit (mentioned in 39.1% of positive reviews vs 16.1% of negative), value for money in computers (37.6% vs 9.0%) and quality in clothing (47.4% vs 21.4%).

## Recommendations

| Category | Action | Evidence |
| --- | --- | --- |
| Tablets | Offer price protection after purchase and faster return handling | Customer service +18.6 pp; 降价, 退货 |
| Phones | Escalate crash and battery reports to the supplier | Quality +17.8 pp; 死机, 电池 |
| Water heaters | Show installation fees on the product page before purchase | Price +29.0 pp; 安装费 |
| Shampoo | Show authenticity proof (brand authorisation) on the listing | Authenticity +13.4 pp; 假货 |
| Fruit | Run a quality check on the dragon-fruit supplier | 火龙果: 9.5% vs 0.2% |
| Mengniu dairy | Treat as a brand-communication issue, not a product fix | Brand trust +17.2 pp; 抵制 |

Very short reviews are a quick alert signal: 72% of reviews with 10 characters or fewer are negative.

## Limitations

- The labels are balanced by design and the data has no dates, ratings or product IDs, so trends over time and true satisfaction rates cannot be measured.
- Themes are matched by keywords; a phrase like "没有质量问题" (no quality problem) still counts as a quality mention. The gap between negative and positive reviews reduces this bias but does not remove it.
- Water heaters (571 reviews) and Mengniu dairy (2,032) are small samples.
