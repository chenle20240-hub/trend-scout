"""页面1：趋势雷达 — Google Trends 数据可视化"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="趋势雷达", page_icon="📈", layout="wide")
st.title("📈 趋势雷达")
st.caption("基于 Google Trends 的实时搜索趋势分析")

# ===== 关键词输入 =====
col1, col2 = st.columns([3, 1])
with col1:
    keywords_input = st.text_input(
        "输入关键词（多个用逗号分隔，最多5个）",
        placeholder="例如：portable power station, camping lantern, pet camera",
    )
with col2:
    timeframe = st.selectbox("时间范围", [
        ("近3个月", "today 3-m"),
        ("近12个月", "today 12-m"),
        ("近5年", "today 5-y"),
    ], format_func=lambda x: x[0])

search_btn = st.button("🔍 搜索趋势", type="primary", use_container_width=True)

if search_btn and keywords_input:
    keywords = [k.strip() for k in keywords_input.split(",") if k.strip()][:5]

    with st.spinner(f"正在分析 {', '.join(keywords)} 的趋势数据..."):
        try:
            from collectors.google_trends import (
                get_interest_over_time, get_interest_by_region,
                get_related_queries, calculate_growth_rate,
            )

            # 搜索热度时间线
            st.subheader("搜索热度趋势")
            interest_df = get_interest_over_time(keywords, timeframe[1])

            if not interest_df.empty:
                fig = px.line(
                    interest_df, x=interest_df.index, y=keywords,
                    title="搜索热度指数（0-100）",
                    labels={"value": "搜索指数", "variable": "关键词"},
                )
                fig.update_layout(hovermode="x unified")
                st.plotly_chart(fig, use_container_width=True)

                # 增长率统计
                st.subheader("增长率")
                growth_cols = st.columns(len(keywords))
                for i, kw in enumerate(keywords):
                    growth = calculate_growth_rate(interest_df, kw)
                    with growth_cols[i]:
                        delta_color = "normal" if growth >= 0 else "inverse"
                        st.metric(kw, f"指数 {int(interest_df[kw].iloc[-1])}", f"{growth*100:+.1f}%", delta_color=delta_color)
            else:
                st.warning("未获取到搜索热度数据")

            # 地区热度
            st.subheader("🌍 地区热度分布")
            try:
                region_df = get_interest_by_region(keywords[:1], timeframe[1])
                if not region_df.empty:
                    kw = keywords[0]
                    region_sorted = region_df[kw].sort_values(ascending=False).head(15)
                    fig_region = px.bar(
                        x=region_sorted.values, y=region_sorted.index,
                        orientation="h", title=f"'{kw}' 各国搜索热度",
                        labels={"x": "搜索指数", "y": "国家/地区"},
                    )
                    fig_region.update_layout(yaxis=dict(autorange="reversed"))
                    st.plotly_chart(fig_region, use_container_width=True)
            except Exception as e:
                st.info(f"地区数据获取受限: {e}")

            # 相关查询
            st.subheader("🔥 相关上升查询")
            try:
                related = get_related_queries(keywords[:1], timeframe[1])
                kw = keywords[0]
                rising = related.get(kw, {}).get("rising")
                if rising is not None and not rising.empty:
                    st.dataframe(rising.head(15), use_container_width=True)
                else:
                    st.info("暂无上升查询数据")
            except Exception as e:
                st.info(f"相关查询获取受限: {e}")

        except Exception as e:
            st.error(f"数据获取失败: {e}")
            st.info("Google Trends 可能限流，请稍后重试")

elif search_btn:
    st.warning("请输入至少一个关键词")
