"""页面3：AI 分析师 — 自然语言问答"""
import streamlit as st

st.set_page_config(page_title="AI 分析师", page_icon="🤖", layout="wide")
st.title("🤖 AI 分析师")
st.caption("向 AI 提问任何选品和趋势问题，获取数据驱动的建议")

# 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 展示历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 用户输入
prompt = st.chat_input("问我任何选品问题，例如：最近户外用品有什么新趋势？")

if prompt:
    # 展示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 构建上下文
    context = {}
    try:
        from database.models import get_latest_scores
        scores = get_latest_scores(10)
        if scores:
            context["历史评分数据"] = "\n".join(
                f"- {s['keyword']}: 蓝海评分 {s['blue_ocean_score']}, 增长 {s['search_growth']}"
                for s in scores
            )
    except Exception:
        pass

    # AI 回复
    with st.chat_message("assistant"):
        with st.spinner("AI 正在思考..."):
            try:
                from ai_engine.llm_engine import LLMEngine
                ai = LLMEngine()
                response = ai.answer_question(prompt, context)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                error_msg = f"AI 暂时无法回答: {e}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# 侧边栏快捷问题
st.sidebar.markdown("### 💡 试试这些问题")
quick_questions = [
    "最近什么品类搜索增长最快？",
    "便携储能产品的竞争格局如何？",
    "适合新手的低门槛品类有哪些？",
    "哪些品类毛利率最高？",
    "户外用品有什么新趋势？",
]
for q in quick_questions:
    if st.sidebar.button(q, use_container_width=True):
        st.session_state.messages.append({"role": "user", "content": q})
        st.rerun()
