"""Google Trends 数据采集 — 参考 Live_googletrends_dashboard"""
import time
import pandas as pd
from pytrends.request import TrendReq
from config import TRENDS_TIMEFRAME, TRENDS_GEO, TRENDS_REQUEST_INTERVAL


def get_pytrends():
    """创建 Pytrends 实例"""
    return TrendReq(hl="zh-CN", tz=480, timeout=(10, 25))


def get_interest_over_time(keywords, timeframe=None, geo=None):
    """
    获取关键词搜索热度时间线
    keywords: 关键词列表（最多5个）
    返回: DataFrame，列=关键词，行=日期，值=搜索指数(0-100)
    """
    pt = get_pytrends()
    pt.build_payload(
        keywords[:5],
        timeframe=timeframe or TRENDS_TIMEFRAME,
        geo=geo or TRENDS_GEO,
    )
    time.sleep(TRENDS_REQUEST_INTERVAL)
    df = pt.interest_over_time()
    if "isPartial" in df.columns:
        df = df.drop(columns=["isPartial"])
    return df


def get_interest_by_region(keywords, timeframe=None, geo=None):
    """获取地区热度分布"""
    pt = get_pytrends()
    pt.build_payload(
        keywords[:5],
        timeframe=timeframe or TRENDS_TIMEFRAME,
        geo=geo or TRENDS_GEO,
    )
    time.sleep(TRENDS_REQUEST_INTERVAL)
    return pt.interest_by_region(resolution="COUNTRY", inc_low_vol=True)


def get_related_queries(keywords, timeframe=None, geo=None):
    """获取相关查询词（上升 + 热门）"""
    pt = get_pytrends()
    pt.build_payload(
        keywords[:5],
        timeframe=timeframe or TRENDS_TIMEFRAME,
        geo=geo or TRENDS_GEO,
    )
    time.sleep(TRENDS_REQUEST_INTERVAL)
    return pt.related_queries()


def get_trending_searches(geo="united_states"):
    """获取实时热搜词"""
    pt = get_pytrends()
    time.sleep(TRENDS_REQUEST_INTERVAL)
    return pt.trending_searches(pn=geo)


def calculate_growth_rate(df, keyword):
    """
    计算近3个月 vs 前3个月的搜索增长率
    返回: float（如 0.56 表示增长56%）
    """
    if df.empty or keyword not in df.columns:
        return 0.0
    values = df[keyword].values
    mid = len(values) // 2
    if mid == 0:
        return 0.0
    recent = values[mid:].mean()
    earlier = values[:mid].mean()
    if earlier == 0:
        return 1.0 if recent > 0 else 0.0
    return round((recent - earlier) / earlier, 4)


def analyze_keyword(keyword, timeframe=None, geo=None):
    """
    一站式分析单个关键词，返回结构化结果
    """
    tf = timeframe or TRENDS_TIMEFRAME
    g = geo or TRENDS_GEO

    # 搜索热度
    interest_df = get_interest_over_time([keyword], tf, g)
    growth = calculate_growth_rate(interest_df, keyword)
    current_index = int(interest_df[keyword].iloc[-1]) if not interest_df.empty else 0

    # 地区分布
    try:
        region_df = get_interest_by_region([keyword], tf, g)
        region_data = region_df[keyword].to_dict() if not region_df.empty else {}
        # 只保留 top 10 地区
        region_data = dict(sorted(region_data.items(), key=lambda x: x[1], reverse=True)[:10])
    except Exception:
        region_data = {}

    # 相关查询
    try:
        related = get_related_queries([keyword], tf, g)
        rising = related.get(keyword, {}).get("rising")
        related_list = rising["query"].tolist()[:10] if rising is not None and not rising.empty else []
    except Exception:
        related_list = []

    return {
        "keyword": keyword,
        "current_index": current_index,
        "growth_rate_3m": growth,
        "interest_data": interest_df.to_dict() if not interest_df.empty else {},
        "region_data": region_data,
        "related_queries": related_list,
    }
