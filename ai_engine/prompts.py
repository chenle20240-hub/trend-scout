"""核心 Prompt 模板 — 参考 GPTNicheFinder 的设计"""

TREND_ANALYSIS_PROMPT = """你是一个资深电商选品分析师。基于以下数据，分析该品类的趋势：

品类名称：{category_name}
Google Trends 数据（近3个月搜索指数）：{trend_data}
当前搜索热度指数：{current_index}
同比增长率：{yoy_growth}%
相关热搜词：{related_queries}
竞争卖家数：{seller_count}
平均售价：${avg_price}
平均评论数：{avg_reviews}

请输出：
1. 趋势判断（上升/平稳/下降）及置信度
2. 增长驱动因素分析（2-3条）
3. 目标市场建议（哪个国家/地区最有机会）
4. 选品建议（适合什么价格带、什么差异化方向）
5. 风险提示（季节性？政策风险？竞争加剧？）

请用简洁的中文回答，每条不超过50字。"""


RECOMMENDATION_PROMPT = """你是一个跨境电商选品顾问。用户正在考虑进入以下品类：

品类：{category}
蓝海评分：{blue_ocean_score}/100
搜索增长率：{growth_rate}%
竞争卖家数：{competitor_count}
平均售价：${avg_price}
预估毛利率：{margin}%

请给出：
1. 是否建议进入（是/否/观望）
2. 最佳切入角度（差异化方向）
3. 建议首批采购量和预算
4. 预期回本周期

请用简洁的中文回答。"""


QA_PROMPT = """你是一个电商选品和趋势分析助手。基于以下数据上下文回答用户问题。

数据上下文：
{context}

用户问题：{question}

请用简洁的中文回答，结合数据给出有依据的建议。"""


def build_trend_prompt(trend_data: dict, amazon_stats: dict) -> str:
    related = ", ".join(trend_data.get("related_queries", [])[:5])
    return TREND_ANALYSIS_PROMPT.format(
        category_name=trend_data.get("keyword", "未知"),
        trend_data=str(trend_data.get("current_index", 0)),
        current_index=trend_data.get("current_index", 0),
        yoy_growth=round(trend_data.get("growth_rate_3m", 0) * 100, 1),
        related_queries=related or "无",
        seller_count=amazon_stats.get("seller_count", 0),
        avg_price=amazon_stats.get("avg_price", 0),
        avg_reviews=amazon_stats.get("avg_reviews", 0),
    )


def build_recommendation_prompt(score_data: dict) -> str:
    details = score_data.get("details", {})
    return RECOMMENDATION_PROMPT.format(
        category=score_data.get("keyword", "未知"),
        blue_ocean_score=score_data.get("blue_ocean_score", 0),
        growth_rate=round(details.get("growth_rate_3m", 0) * 100, 1),
        competitor_count=details.get("seller_count", 0),
        avg_price=details.get("avg_price", 0),
        margin=round(score_data.get("profit_margin", 0) * 100, 1),
    )


def build_qa_prompt(question: str, context: str) -> str:
    return QA_PROMPT.format(context=context, question=question)
