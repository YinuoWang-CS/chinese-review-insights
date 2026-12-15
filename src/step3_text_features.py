"""Step 3: split each review into words (jieba) and tag complaint themes.

Outputs in data/processed/:
  review_tokens.csv   one row per (review, distinct word); stopwords and 1-character words removed
  review_themes.csv   one row per (review, theme) when the review mentions a theme keyword
"""

import re
import sys
from pathlib import Path

import jieba
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

CHINESE_WORD = re.compile(r"^[一-鿿]{2,}$")  # 2+ Chinese characters, nothing else


def load_stopwords() -> set:
    text = config.STOPWORDS_PATH.read_text(encoding="utf-8")
    return {line.strip() for line in text.splitlines() if line.strip()}


def tokenize(text: str, stopwords: set) -> list:
    """Distinct content words of one review, in first-seen order."""
    words = []
    for word in jieba.lcut(text):
        if CHINESE_WORD.match(word) and word not in stopwords and word not in words:
            words.append(word)
    return words


def main():
    jieba.setLogLevel(60)  # hide jieba's start-up messages
    reviews = pd.read_csv(config.CLEAN_CSV)
    stopwords = load_stopwords()

    token_rows = []
    for review_id, text in zip(reviews["review_id"], reviews["review_text"]):
        for word in tokenize(text, stopwords):
            token_rows.append((review_id, word))
    tokens = pd.DataFrame(token_rows, columns=["review_id", "word"])
    tokens.to_csv(config.PROCESSED_DIR / "review_tokens.csv", index=False)

    theme_rows = []
    for review_id, text in zip(reviews["review_id"], reviews["review_text"]):
        for theme_id, (_, _, keywords) in config.THEMES.items():
            if any(keyword in text for keyword in keywords):
                theme_rows.append((review_id, theme_id))
    themes = pd.DataFrame(theme_rows, columns=["review_id", "theme_id"])
    themes.to_csv(config.PROCESSED_DIR / "review_themes.csv", index=False)

    print(f"Tokens: {len(tokens):,} rows, {tokens['word'].nunique():,} distinct words")
    print(f"Theme tags: {len(themes):,} rows; "
          f"{themes['review_id'].nunique() / len(reviews):.1%} of reviews mention a theme")


if __name__ == "__main__":
    main()
