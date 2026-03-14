"""页面4：数据大盘 — 数据可视化与导出"""
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="数据大盘", page_icon="📊", layout="wide")
st.title("📊 数据大盘")
st.caption("品类数据可视化与导出")

# ===== 评分排行 =====
st.subheader("🏆 蓝海评分排行榜")
try:
    from database.models import get_latest_scores
    scores = get_latest_scores(50)

    if scores:
        df = pd.DataFrame(scores)
        display_cols = ["keyword", "blue_ocean_score", "search_growth", "competition",
                        "review_barrier", "supply_readiness", "profit_margin", "seasonality_risk", "date"]
        display_names = ["品类", "蓝海评分", "搜索增长", "竞争度", "评论门槛",
                         "供应链成熟度", "毛利率", "季节性风险", "日期"]
        df_display = df[[c for c in display_cols if c in df.columns]].copy()
        df_display.columns = display_names[:len(df_display.columns)]

        st.dataframe(
            df_display.style.background_gradient(subset=["蓝海评分"], cmap="RdYlGn"),
            use_container_width=True,
            hide_index=True,
        )

        # 评分分布图
        st.subheader("📊 评分分布")
        fig = px.bar(
            df_display.sort_values("蓝海评分", ascending=True),
            x="蓝海评分", y="品类",
            orientation="h",
            color="蓝海评分",
            color_continuous_scale="RdYlGn",
        )
        st.plotly_chart(fig, use_container_width=True)

        # 散点图：增长 vs 竞争
        if "搜索增长" in df_display.columns and "竞争度" in df_display.columns:
            st.subheader("📊 增长 vs 竞争矩阵")
            fig2 = px.scatter(
                df_display, x="搜索增长", y="竞争度",
                text="品类", size="蓝海评分",
                color="蓝海评分", color_continuous_scale="RdYlGn",
                title="理想区域：右下角（高增长、低竞争）",
            )
            fig2.update_traces(textposition="top center")
            st.plotly_chart(fig2, use_container_width=True)

        # 数据导出
        st.divider()
        st.subheader("📥 数据导出")
        csv = df_display.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="下载 CSV",
            data=csv,
            file_name="蓝海评分数据.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.info("暂无评分数据。请先到「蓝海选品」页面分析品类。")

except Exception as e:
    st.info(f"暂无数据: {e}")

# ===== 趋势历史 =====
st.divider()
st.subheader("📈 品类趋势历史")
keyword_input = st.text_input("输入品类关键词查看历史", placeholder="例如：portable power station")
if keyword_input:
    try:
        from database.models import get_trend_history
        history = get_trend_history(keyword_input)
        if history:
            df_h = pd.DataFrame(history)
            fig3 = px.line(df_h, x="date", y="search_index", title=f"'{keyword_input}' 搜索指数历史")
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info(f"暂无 '{keyword_input}' 的历史数据")
    except Exception:
        st.info("暂无历史数据")
