"""Run the whole pipeline: download -> clean -> text features -> database -> SQL analysis -> charts."""

from src import (step1_download, step2_clean, step3_text_features, step4_build_db,
                 step5_run_analysis, step6_make_charts)

STEPS = [
    ("1. Download data", step1_download),
    ("2. Clean reviews", step2_clean),
    ("3. Words and themes", step3_text_features),
    ("4. Build database", step4_build_db),
    ("5. Run SQL analysis", step5_run_analysis),
    ("6. Charts and Tableau files", step6_make_charts),
]

if __name__ == "__main__":
    for title, module in STEPS:
        print(f"\n===== {title} =====")
        module.main()
    print("\nDone. See outputs/, figures/ and reports/insights.md")
