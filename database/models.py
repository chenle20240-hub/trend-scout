"""数据模型定义与数据库初始化"""
import sqlite3
import json
from datetime import datetime
from config import DB_PATH


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT NOT NULL,
            category TEXT DEFAULT '',
            date DATE NOT NULL,
            search_index INTEGER DEFAULT 0,
            growth_rate_3m FLOAT DEFAULT 0.0,
            related_queries TEXT DEFAULT '[]',
            region_data TEXT DEFAULT '{}',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT NOT NULL,
            platform TEXT DEFAULT 'amazon',
            title TEXT DEFAULT '',
            bsr_rank INTEGER DEFAULT 0,
            price FLOAT DEFAULT 0.0,
            rating FLOAT DEFAULT 0.0,
            review_count INTEGER DEFAULT 0,
            seller_count INTEGER DEFAULT 0,
            date DATE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT NOT NULL,
            blue_ocean_score FLOAT DEFAULT 0.0,
            search_growth FLOAT DEFAULT 0.0,
            competition FLOAT DEFAULT 0.0,
            review_barrier FLOAT DEFAULT 0.0,
            supply_readiness FLOAT DEFAULT 0.0,
            profit_margin FLOAT DEFAULT 0.0,
            seasonality_risk FLOAT DEFAULT 0.0,
            ai_summary TEXT DEFAULT '',
            ai_recommendation TEXT DEFAULT '',
            date DATE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT NOT NULL,
            supplier_name TEXT DEFAULT '',
            platform TEXT DEFAULT '1688',
            price_range TEXT DEFAULT '',
            moq INTEGER DEFAULT 0,
            location TEXT DEFAULT '',
            credit_level TEXT DEFAULT '',
            url TEXT DEFAULT '',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_trends_keyword_date ON trends(keyword, date);
        CREATE INDEX IF NOT EXISTS idx_products_keyword_date ON products(keyword, date);
        CREATE INDEX IF NOT EXISTS idx_scores_keyword_date ON scores(keyword, date);
        CREATE INDEX IF NOT EXISTS idx_suppliers_keyword ON suppliers(keyword);
    """)

    conn.commit()
    conn.close()


def save_trend(keyword, date, search_index, growth_rate_3m=0.0,
               related_queries=None, region_data=None, category=""):
    """保存趋势数据"""
    conn = get_connection()
    conn.execute(
        """INSERT INTO trends (keyword, category, date, search_index, growth_rate_3m, related_queries, region_data)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (keyword, category, date, search_index, growth_rate_3m,
         json.dumps(related_queries or [], ensure_ascii=False),
         json.dumps(region_data or {}, ensure_ascii=False))
    )
    conn.commit()
    conn.close()


def save_score(keyword, date, score_data):
    """保存蓝海评分"""
    conn = get_connection()
    conn.execute(
        """INSERT INTO scores (keyword, date, blue_ocean_score, search_growth, competition,
           review_barrier, supply_readiness, profit_margin, seasonality_risk, ai_summary, ai_recommendation)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (keyword, date, score_data.get("blue_ocean_score", 0),
         score_data.get("search_growth", 0), score_data.get("competition", 0),
         score_data.get("review_barrier", 0), score_data.get("supply_readiness", 0),
         score_data.get("profit_margin", 0), score_data.get("seasonality_risk", 0),
         score_data.get("ai_summary", ""), score_data.get("ai_recommendation", ""))
    )
    conn.commit()
    conn.close()


def get_latest_scores(limit=50):
    """获取最新的蓝海评分排行"""
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM scores ORDER BY date DESC, blue_ocean_score DESC LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_trend_history(keyword, days=90):
    """获取关键词的趋势历史"""
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM trends WHERE keyword = ? ORDER BY date DESC LIMIT ?""",
        (keyword, days)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_suppliers(keyword):
    """获取关键词对应的供应商"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM suppliers WHERE keyword = ?", (keyword,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
