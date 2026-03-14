"""页面2：蓝海选品 — 品类机会评分"""
import streamlit as st
import plotly.graph_objects as go
from datetime import date

st.set_page_config(page_title="蓝海选品", page_icon="🔵", layout="wide")
st.title("🔵 蓝海选品")
st.caption("多维度品类机会评分，发现蓝海市场")

# ===== 输入 =====
col1, col2 = st.columns([3, 1])
with col1:
    keyword = st.text_input("输入品类关键词", placeholder="例如：portable power station")
with col2:
    supplier_count = st.number_input("1688 供应商数量（可选）", min_value=0, value=0, step=1)

analyze_btn = st.button("🔵 开始评分", type="primary", use_container_width=True)

if analyze_btn and keyword:
    with st.spinner(f"正在分析 '{keyword}' 的蓝海机会..."):
        try:
            from collectors.google_trends import analyze_keyword
            from collectors.amazon_scraper import get_category_stats
            from processors.trend_scorer import score_keyword

            # Step 1: Google Trends 数据
            st.info("📈 正在获取 Google Trends 数据...")
            trend_data = analyze_keyword(keyword)

            # Step 2: Amazon 数据
            st.info("🛒 正在获取 Amazon 竞争数据...")
            amazon_stats = get_category_stats(keyword)

            # Step 3: 计算评分
            score = score_keyword(trend_data, amazon_stats, supplier_count)

            # ===== 展示结果 =====
            st.divider()

            # 总评分
            from utils.helpers import format_score, score_color, format_growth
            color = score_color(score["blue_ocean_score"])
            grade = format_score(score["blue_ocean_score"])

            st.markdown(f"### 蓝海评分：<span style='color:{color};font-size:2em'>{score['blue_ocean_score']}</span> / 100 — {grade}", unsafe_allow_html=True)

            # 分项评分
            st.subheader("分项得分")
            cols = st.columns(6)
            labels = ["搜索增长", "竞争度(低=好)", "评论门槛(低=好)", "供应链成熟度", "毛利率", "稳定性(低=好)"]
            keys = ["search_growth", "competition", "review_barrier", "supply_readiness", "profit_margin", "seasonality_risk"]
            for i, (label, key) in enumerate(zip(labels, keys)):
                with cols[i]:
                    val = score.get(key, 0)
                    st.metric(label, f"{val:.2f}")

            # 雷达图
            st.subheader("能力雷达图")
            categories = ["搜索增长", "低竞争", "低门槛", "供应链", "毛利率", "稳定性"]
            values = [
                score["search_growth"],
                1 - score["competition"],
                1 - score["review_barrier"],
                score["supply_readiness"],
                score["profit_margin"],
                1 - score["seasonality_risk"],
            ]
            fig = go.Figure(data=go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                line_color=color,
            ))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)

            # 详细数据
            st.subheader("详细数据")
            details = score["details"]
            d_cols = st.columns(4)
            with d_cols[0]:
                st.metric("搜索增长率", format_growth(details["growth_rate_3m"]))
            with d_cols[1]:
                st.metric("当前搜索指数", details["current_index"])
            with d_cols[2]:
                st.metric("卖家数量", details["seller_count"])
            with d_cols[3]:
                st.metric("平均售价", f"${details['avg_price']}")

            # AI 分析
            st.subheader("🤖 AI 趋势分析")
            with st.spinner("AI 正在分析..."):
                try:
                    from ai_engine.llm_engine import LLMEngine
                    ai = LLMEngine()
                    analysis = ai.analyze_trend(trend_data, amazon_stats)
                    st.markdown(analysis["analysis"])

                    st.subheader("🤖 AI 选品建议")
                    rec = ai.generate_recommendation(score)
                    st.markdown(rec["recommendation"])
                except Exception as e:
                    st.warning(f"AI 分析暂不可用: {e}")

            # 保存到数据库
            try:
                from database.models import save_score
                save_score(keyword, str(date.today()), score)
            except Exception:
                pass

        except Exception as e:
            st.error(f"分析失败: {e}")

elif analyze_btn:
    st.warning("请输入品类关键词")

# ===== 历史评分排行 =====
st.divider()
st.subheader("📋 历史评分排行")
try:
    from database.models import get_latest_scores
    scores = get_latest_scores(20)
    if scores:
        import pandas as pd
        df = pd.DataFrame(scores)[["keyword", "blue_ocean_score", "search_growth", "competition", "profit_margin", "date"]]
        df.columns = ["品类", "蓝海评分", "搜索增长", "竞争度", "毛利率", "日期"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("暂无历史评分记录，请先分析一个品类")
except Exception:
    st.info("暂无历史数据")
