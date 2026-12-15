"""Shared settings: file paths, category names and the complaint-theme dictionary."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs"
FIGURE_DIR = ROOT / "figures"
DASHBOARD_DIR = ROOT / "dashboard_data"
SQL_DIR = ROOT / "sql"

DATA_URL = (
    "https://raw.githubusercontent.com/SophonPlus/ChineseNlpCorpus/master/"
    "datasets/online_shopping_10_cats/online_shopping_10_cats.zip"
)
RAW_CSV = RAW_DIR / "online_shopping_10_cats.csv"
CLEAN_CSV = PROCESSED_DIR / "reviews_clean.csv"
SQLITE_PATH = PROCESSED_DIR / "reviews.db"
STOPWORDS_PATH = ROOT / "data" / "stopwords_zh.txt"

SHORT_REVIEW_CHARS = 5  # reviews shorter than this are flagged as "short"

# Chinese category name -> (id, English name, category group)
CATEGORIES = {
    "书籍": (1, "Books", "Media"),
    "平板": (2, "Tablets", "Electronics"),
    "手机": (3, "Phones", "Electronics"),
    "计算机": (4, "Computers", "Electronics"),
    "热水器": (5, "Water heaters", "Home appliances"),
    "水果": (6, "Fruit", "Food"),
    "蒙牛": (7, "Mengniu dairy", "Food"),
    "洗发水": (8, "Shampoo", "Personal care"),
    "衣服": (9, "Clothing", "Fashion"),
    "酒店": (10, "Hotels", "Services"),
}

# Complaint themes: a review mentions a theme if it contains any of its keywords.
# theme_id: (English name, Chinese name, keywords)
THEMES = {
    1: ("Delivery & packaging", "物流包装",
        ["物流", "快递", "发货", "送货", "配送", "到货", "运输", "包装"]),
    2: ("Product quality", "质量问题",
        ["质量", "坏了", "损坏", "破损", "漏水", "故障", "次品", "瑕疵", "掉色", "起球", "死机"]),
    3: ("Authenticity", "真假",
        ["假货", "正品", "假的", "山寨", "水货", "冒牌"]),
    4: ("Customer service", "客服售后",
        ["客服", "服务", "态度", "售后", "退货", "换货", "退款", "前台"]),
    5: ("Price & value", "价格",
        ["价格", "价钱", "贵", "便宜", "不值", "性价比", "降价"]),
    6: ("Size & fit", "尺码",
        ["尺码", "偏大", "偏小", "码数", "尺寸", "太大", "太小"]),
    7: ("Freshness & taste", "新鲜口味",
        ["新鲜", "味道", "口感", "烂", "过期", "日期", "变质"]),
    8: ("Room & facilities", "房间设施",
        ["房间", "隔音", "卫生", "早餐", "设施", "空调", "床"]),
    9: ("Speed & battery", "速度电池",
        ["速度", "卡顿", "很卡", "电池", "发热", "发烫", "充电", "反应慢"]),
    10: ("Scalp effect", "头皮效果",
         ["头屑", "掉发", "脱发", "头皮", "痒", "干枯"]),
    11: ("Content & print", "内容印刷",
         ["内容", "情节", "翻译", "印刷", "纸张", "错别字", "盗版"]),
    12: ("Installation", "安装",
         ["安装", "师傅", "上门", "材料费"]),
    13: ("Brand trust", "品牌信任",
         ["抵制", "良心", "黑心", "有毒", "三聚氰胺", "日货", "不再买", "再也不买"]),
}
