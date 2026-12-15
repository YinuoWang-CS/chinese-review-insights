-- Schema for the review database. Runs on MySQL 8 / MariaDB 10.5+ and on SQLite 3.25+.

DROP TABLE IF EXISTS review_themes;
DROP TABLE IF EXISTS review_tokens;
DROP TABLE IF EXISTS themes;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS categories;

CREATE TABLE categories (
    category_id    INT          PRIMARY KEY,
    name_zh        VARCHAR(20)  NOT NULL,
    name_en        VARCHAR(40)  NOT NULL,
    category_group VARCHAR(40)  NOT NULL
);

CREATE TABLE reviews (
    review_id           INT      PRIMARY KEY,
    category_id         INT      NOT NULL,
    label               TINYINT  NOT NULL,   -- 1 = positive, 0 = negative
    review_text         TEXT     NOT NULL,
    review_length       INT      NOT NULL,   -- characters, after cleaning
    is_short            TINYINT  NOT NULL,   -- fewer than 5 characters
    has_fullwidth_alnum TINYINT  NOT NULL,   -- full-width letters or digits, e.g. Ａ１
    has_repeated_punct  TINYINT  NOT NULL,   -- e.g. !!! or 。。。
    has_repeated_chars  TINYINT  NOT NULL,   -- the same character 4+ times
    FOREIGN KEY (category_id) REFERENCES categories (category_id)
);

CREATE TABLE themes (
    theme_id INT          PRIMARY KEY,
    theme_en VARCHAR(40)  NOT NULL,
    theme_zh VARCHAR(20)  NOT NULL
);

-- One row per review and theme it mentions.
CREATE TABLE review_themes (
    review_id INT NOT NULL,
    theme_id  INT NOT NULL,
    PRIMARY KEY (review_id, theme_id),
    FOREIGN KEY (review_id) REFERENCES reviews (review_id),
    FOREIGN KEY (theme_id)  REFERENCES themes (theme_id)
);

-- One row per review and distinct word (after removing stopwords).
CREATE TABLE review_tokens (
    review_id INT         NOT NULL,
    word      VARCHAR(50) NOT NULL,
    PRIMARY KEY (review_id, word),
    FOREIGN KEY (review_id) REFERENCES reviews (review_id)
);

CREATE INDEX idx_reviews_category ON reviews (category_id, label);
CREATE INDEX idx_tokens_word ON review_tokens (word);
