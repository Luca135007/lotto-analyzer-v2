"""
Lotto Dashboard v2.0
時間窗切換 + 互動視覺化
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from analyzer import MultiWindowAnalyzer
from predictor import WeightedPredictor

st.set_page_config(page_title="Lotto Analyzer v2.0", page_icon="🎰", layout="wide")

st.title("🎰 大樂透統計分析儀表板 v2.0")
st.caption("資料區間：2004/01 ~ 至今 | 多時間窗加權分析")

analyzer = MultiWindowAnalyzer()
predictor = WeightedPredictor()

# Sidebar
with st.sidebar:
    st.header("🎛️ 控制面板")
    window = st.selectbox(
        "選擇時間窗",
        options=list(MultiWindowAnalyzer.WINDOWS.keys()),
        format_func=lambda k: MultiWindowAnalyzer.WINDOWS[k]["label"],
    )
    st.markdown("---")
    st.markdown("### ⚖️ 預設權重")
    st.markdown("""
    - 全部：30%
    - 近 5 年：20%
    - 近 100 期：30%
    - 遺漏值：20%
    """)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 頻率分析", "⏰ 遺漏值", "🎯 推薦號碼", "📋 原始資料"])

with tab1:
    st.subheader(f"頻率分佈 - {MultiWindowAnalyzer.WINDOWS[window]['label']}")
    freq = analyzer.frequency(window)
    df_freq = pd.DataFrame({"號碼": list(freq.keys()), "次數": list(freq.values())})
    
    fig = go.Figure(data=[go.Bar(
        x=df_freq["號碼"], y=df_freq["次數"],
        marker_color=df_freq["次數"],
        marker_colorscale="RdYlBu_r",
    )])
    fig.update_layout(
        title="號碼出現次數",
        xaxis_title="號碼", yaxis_title="次數",
        height=420, template="plotly_dark"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    sorted_f = sorted(freq.items(), key=lambda x: -x[1])
    with col1:
        st.markdown("### 🔥 熱門 Top 10")
        st.dataframe(pd.DataFrame(sorted_f[:10], columns=["號碼", "次數"]),
                     hide_index=True, use_container_width=True)
    with col2:
        st.markdown("### ❄️ 冷門 Bot 10")
        st.dataframe(pd.DataFrame(sorted_f[-10:], columns=["號碼", "次數"]),
                     hide_index=True, use_container_width=True)

with tab2:
    st.subheader("⏰ 遺漏值分析（距今多少期未開出）")
    miss = analyzer.missing_values()
    df_miss = pd.DataFrame({"號碼": list(miss.keys()), "未開出期數": list(miss.values())})
    df_miss = df_miss.sort_values("未開出期數", ascending=False)
    
    fig = px.bar(df_miss, x="號碼", y="未開出期數",
                 color="未開出期數", color_continuous_scale="Reds",
                 template="plotly_dark", height=420)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("### 🎯 久未開出 Top 10（補開機會高）")
    st.dataframe(df_miss.head(10).reset_index(drop=True),
                 hide_index=True, use_container_width=True)

with tab3:
    st.subheader("🎯 加權推薦號碼")
    if st.button("🎲 重新產生 5 注", type="primary"):
        st.session_state["combos"] = predictor.generate_combinations(5)
    
    if "combos" not in st.session_state:
        st.session_state["combos"] = predictor.generate_combinations(5)
    
    for i, (picks, strategy) in enumerate(st.session_state["combos"], 1):
        cols = st.columns([2, 6, 2])
        with cols[0]:
            st.markdown(f"### 第 {i} 注")
            st.caption(strategy)
        with cols[1]:
            balls = " ".join(
                f"<span style='display:inline-block;width:42px;height:42px;"
                f"border-radius:50%;background:#ff6b6b;color:white;"
                f"text-align:center;line-height:42px;margin:3px;"
                f"font-weight:bold;font-size:16px'>{n:02d}</span>"
                for n in picks
            )
            st.markdown(balls, unsafe_allow_html=True)
        with cols[2]:
            odd = sum(1 for x in picks if x % 2)
            st.metric("和值", sum(picks))
            st.caption(f"{odd}奇{6-odd}偶")
    
    st.warning("⚠️ 彩券為獨立隨機事件，本推薦僅供娛樂參考。請理性投注、量力而為。")

with tab4:
    st.subheader("📋 歷史開獎資料")
    rows = analyzer.db.fetch_draws(limit=200)
    df = pd.DataFrame(rows)
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        st.caption(f"資料庫總期數: {analyzer.db.count()}")
