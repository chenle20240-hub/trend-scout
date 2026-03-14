"""全局配置管理"""
import os
from dotenv import load_dotenv

load_dotenv()

# AI 配置
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "claude-haiku-4-5-20251001")
AI_API_BASE = os.getenv("AI_API_BASE", "")

# 数据库
DB_PATH = os.path.join(os.path.dirname(__file__), "database", "trend_scout.db")

# Google Trends 采集配置
TRENDS_TIMEFRAME = "today 3-m"  # 默认近3个月
TRENDS_GEO = ""  # 全球
TRENDS_REQUEST_INTERVAL = 8  # 请求间隔秒数，防限流

# Amazon 采集配置
AMAZON_REQUEST_INTERVAL_MIN = 3
AMAZON_REQUEST_INTERVAL_MAX = 8
AMAZON_MARKETPLACE = "US"

# 蓝海评分权重
SCORE_WEIGHTS = {
    "search_growth": 25,
    "competition": 20,
    "review_barrier": 15,
    "supply_readiness": 15,
    "profit_margin": 15,
    "seasonality": 10,
}

# Streamlit 页面配置
PAGE_TITLE = "流量获取平台 - 热点流量发现 + 选品辅助"
PAGE_ICON = "🔍"
