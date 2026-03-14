"""流量获取平台 — Streamlit 主入口"""
import streamlit as st
from database.models import init_db
from config import PAGE_TITLE, PAGE_ICON

# 初始化数据库
init_db()

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.sidebar.title("流量获取平台")
st.sidebar.caption("热点流量发现 + 选品辅助")
st.sidebar.divider()
st.sidebar.page_link("app.py", label="首页", icon="🏠")
st.sidebar.page_link("pages/1_趋势雷达.py", label="趋势雷达", icon="📈")
st.sidebar.page_link("pages/2_蓝海选品.py", label="蓝海选品", icon="🔵")
st.sidebar.page_link("pages/3_AI分析师.py", label="AI 分析师", icon="🤖")
st.sidebar.page_link("pages/4_数据大盘.py", label="数据大盘", icon="📊")

# ===== 首页 =====
st.title("🔍 流量获取平台")
st.subheader("热点流量发现 + 选品辅助系统")
st.divider()

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("### 📈 趋势发现")
    st.markdown("实时监控 Google Trends 搜索趋势，发现正在增长的品类机会")
with col2:
    st.markdown("### 🔵 蓝海评分")
    st.markdown("多维度蓝海机会评分算法，快速筛选高潜力低竞争品类")
with col3:
    st.markdown("### 🤖 AI 分析")
    st.markdown("AI 深度分析品类趋势，生成选品建议和市场报告")

st.divider()

st.markdown("### 快速开始")
st.markdown("""
1. **趋势雷达** — 输入关键词，查看搜索热度趋势、地区分布、相关查询
2. **蓝海选品** — 输入品类关键词，获取蓝海机会评分和竞争分析
3. **AI 分析师** — 向 AI 提问任何选品问题，获取数据驱动的建议
4. **数据大盘** — 查看历史评分排行、价格分布、数据导出
""")

st.divider()
st.caption("流量获取平台 v0.1 | 基于 Google Trends + Amazon 数据 + AI 分析")
