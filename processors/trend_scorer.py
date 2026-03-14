"""蓝海机会评分算法 — 核心自研模块"""
from config import SCORE_WEIGHTS


def calculate_blue_ocean_score(
    search_growth_rate: float,
    competition_density: float,
    review_barrier: float,
    supply_readiness: float,
    profit_margin: float,
    seasonality_risk: float,
) -> float:
    """
    蓝海机会评分：0-100 分，分数越高 = 机会越大

    参数说明（均为 0-1 之间的归一化值）：
        search_growth_rate: 搜索增长率（近3月 vs 前3月）
        competition_density: 竞争密度（卖家数/搜索量）
        review_barrier: 评论门槛（头部商品平均评论数，归一化）
        supply_readiness: 供应链成熟度（1688供应商数量，归一化）
        profit_margin: 预估毛利率
        seasonality_risk: 季节性风险（波动系数，越低越好）
    """
    w = SCORE_WEIGHTS
    score = (
        search_growth_rate * w["search_growth"]
        + (1 - competition_density) * w["competition"]
        + (1 - review_barrier) * w["review_barrier"]
        + supply_readiness * w["supply_readiness"]
        + profit_margin * w["profit_margin"]
        + (1 - seasonality_risk) * w["seasonality"]
    )
    return round(min(max(score, 0), 100), 1)


def normalize_growth(growth_rate: float) -> float:
    """将增长率归一化到 0-1，增长 100%+ 映射为 1.0"""
    return min(max(growth_rate, 0), 1.0)


def normalize_review_barrier(avg_reviews: int) -> float:
    """评论门槛归一化：0条=0, 5000+条=1.0"""
    return min(avg_reviews / 5000, 1.0)


def normalize_competition(seller_count: int, monthly_searches: int = 10000) -> float:
    """竞争密度归一化"""
    if monthly_searches == 0:
        return 1.0
    ratio = seller_count / monthly_searches
    return min(ratio * 100, 1.0)


def normalize_supply(supplier_count: int) -> float:
    """供应链成熟度归一化：0个=0, 100+个供应商=1.0"""
    return min(supplier_count / 100, 1.0)


def calculate_seasonality(values: list) -> float:
    """计算季节性风险：标准差/均值，越小越稳定"""
    if not values or len(values) < 2:
        return 0.5
    import numpy as np
    arr = np.array(values, dtype=float)
    mean = arr.mean()
    if mean == 0:
        return 0.5
    return min(float(arr.std() / mean), 1.0)


def score_keyword(trend_data: dict, amazon_stats: dict, supplier_count: int = 0) -> dict:
    """
    综合评分入口：传入趋势数据和Amazon统计，返回完整评分

    trend_data: analyze_keyword() 的返回值
    amazon_stats: get_category_stats() 的返回值
    supplier_count: 1688 供应商数量
    """
    growth = normalize_growth(trend_data.get("growth_rate_3m", 0))

    seller_count = amazon_stats.get("seller_count", 0)
    competition = normalize_competition(seller_count)

    avg_reviews = amazon_stats.get("avg_reviews", 0)
    review_bar = normalize_review_barrier(avg_reviews)

    supply = normalize_supply(supplier_count)

    avg_price = amazon_stats.get("avg_price", 0)
    # 简化毛利估算：假设采购成本为售价的30%，物流占15%
    margin = max((avg_price * 0.55) / avg_price, 0) if avg_price > 0 else 0.3

    # 季节性风险需要时间序列数据
    interest_data = trend_data.get("interest_data", {})
    keyword = trend_data.get("keyword", "")
    if keyword in interest_data:
        values = list(interest_data[keyword].values())
        seasonality = calculate_seasonality(values)
    else:
        seasonality = 0.5

    blue_ocean = calculate_blue_ocean_score(
        growth, competition, review_bar, supply, margin, seasonality
    )

    return {
        "keyword": keyword,
        "blue_ocean_score": blue_ocean,
        "search_growth": round(growth, 3),
        "competition": round(competition, 3),
        "review_barrier": round(review_bar, 3),
        "supply_readiness": round(supply, 3),
        "profit_margin": round(margin, 3),
        "seasonality_risk": round(seasonality, 3),
        "details": {
            "growth_rate_3m": trend_data.get("growth_rate_3m", 0),
            "current_index": trend_data.get("current_index", 0),
            "seller_count": seller_count,
            "avg_price": avg_price,
            "avg_reviews": avg_reviews,
            "supplier_count": supplier_count,
        },
    }
