"""Step 2: clean the raw reviews, flag text noise and save data/processed/reviews_clean.csv.

Cleaning funnel (the count after each step goes to outputs/cleaning_funnel.csv):
  1. raw rows
  2. drop rows with no review text
  3. drop exact duplicates of the same text in the same category
  4. drop texts that appear with both labels (label noise)
  5. drop texts with fewer than 2 characters of content
"""

import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402

FULLWIDTH_ALNUM = re.compile("[０-９Ａ-Ｚａ-ｚ]")  # full-width digits and letters
REPEATED_PUNCT = re.compile(r"([!！?？。.~～,，])\1{2,}")  # e.g. !!! or 。。。
REPEATED_CHARS = re.compile(r"(\w)\1{3,}")  # the same character 4+ times, e.g. 好好好好
NOT_CONTENT = re.compile(r"[\W_]+")  # punctuation, spaces and symbols


def normalize(text: str) -> str:
    """Full-width to half-width (NFKC), remove the byte-order mark, squeeze spaces."""
    text = unicodedata.normalize("NFKC", text.replace("\ufeff", ""))
    return re.sub(r"\s+", " ", text).strip()


def flag(texts: pd.Series, pattern: re.Pattern) -> pd.Series:
    """1 if the pattern occurs in the text, else 0."""
    return texts.map(lambda t: int(pattern.search(t) is not None))


def main():
    raw = pd.read_csv(config.RAW_CSV)
    raw.columns = ["category_zh", "label", "review_raw"]
    funnel = [("Raw reviews", len(raw))]

    df = raw.dropna(subset=["review_raw"]).copy()
    df["review_raw"] = df["review_raw"].astype(str)
    funnel.append(("Has review text", len(df)))

    df["review_text"] = df["review_raw"].map(normalize)
    df = df.drop_duplicates(subset=["category_zh", "review_text"])
    funnel.append(("No duplicates in a category", len(df)))

    labels_per_text = df.groupby("review_text")["label"].transform("nunique")
    df = df[labels_per_text == 1]
    funnel.append(("No conflicting labels", len(df)))

    content_length = df["review_text"].map(lambda t: len(NOT_CONTENT.sub("", t)))
    df = df[content_length >= 2].copy()
    funnel.append(("At least 2 content characters", len(df)))

    # Noise flags are measured on the raw text, before normalisation.
    df["review_length"] = df["review_text"].str.len()
    df["is_short"] = (df["review_length"] < config.SHORT_REVIEW_CHARS).astype(int)
    df["has_fullwidth_alnum"] = flag(df["review_raw"], FULLWIDTH_ALNUM)
    df["has_repeated_punct"] = flag(df["review_raw"], REPEATED_PUNCT)
    df["has_repeated_chars"] = flag(df["review_raw"], REPEATED_CHARS)

    df["category_id"] = df["category_zh"].map(lambda c: config.CATEGORIES[c][0])
    df = df.reset_index(drop=True)
    df.insert(0, "review_id", df.index + 1)

    columns = ["review_id", "category_id", "label", "review_text", "review_length",
               "is_short", "has_fullwidth_alnum", "has_repeated_punct", "has_repeated_chars"]
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df[columns].to_csv(config.CLEAN_CSV, index=False)

    funnel_df = pd.DataFrame(funnel, columns=["step", "reviews"])
    funnel_df["removed"] = (-funnel_df["reviews"].diff()).fillna(0).astype(int)
    funnel_df.to_csv(config.OUTPUT_DIR / "cleaning_funnel.csv", index=False)
    print(funnel_df.to_string(index=False))
    print(f"Saved {len(df):,} clean reviews to {config.CLEAN_CSV}")


if __name__ == "__main__":
    main()
