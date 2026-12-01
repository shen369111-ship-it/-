import streamlit as st
import pandas as pd
import numpy as np
import random

# 页面配置 - 设置为宽屏模式
st.set_page_config(page_title="综合理财助手", layout="wide", initial_sidebar_state="expanded")

# 自定义 CSS 让界面清爽美观
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    div.stButton > button {
        width: 100%;
        border-radius: 5px;
        font-weight: bold;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

# 初始化 session state 用于存储社群动态
if 'posts' not in st.session_state:
    st.session_state.posts = []

# 1. 复合利息计算函数
def calculate_compound_interest(init_inv, monthly_contrib, annual_rate, years):
    month_rate = annual_rate / 12 / 100
    total_months = years * 12
    balance = init_inv
    dates = pd.date_range(start=pd.Timestamp.today(), periods=total_months+1, freq='ME')
    
    data = []
    for date in dates:
        data.append({
            '月份': date.strftime('%Y-%m'),
            '总资产': round(balance, 2)
        })
        balance += monthly_contrib + (balance * month_rate)
    
    df = pd.DataFrame(data)
    return df

# 2. 简易计算器求值函数
def calculate_expression(expression):
    try:
        # 使用 pandas 的 eval 安全处理基础数学运算
        result = pd.eval(expression)
        return float(result)
    except Exception:
        return "输入错误，请输入有效的数学表达式"

# 侧边栏 - 添加跑马灯公告
st.sidebar.markdown("### 📢 实时公告")
st.sidebar.markdown("""
<marquee behavior="scroll" direction="left" scrollamount="4">
💡 复利滚雪球效应：尽早投资并保持特定定额，时间会让资产呈指数增长！欢迎使用综合理财助手！
</marquee>
""", unsafe_allow_html=True)

st.sidebar.header("💡 理财小知识队列")

# 完整知识库
tips_pool = [
    "**复利效应**：尽早投资并保持定额，时间会让资产呈指数级增长。",
    "**记账习惯**：清楚了解每笔收支去向，才能更有针对性地储蓄。",
    "**分散风险**：合理配置资产，不要把所有资金放在同一个篮子里。",
    "**量力而行**：投资应使用闲钱，避免因过度杠杆影响日常生活。",
    "**通胀防御**：适当配置抗通胀资产，避免购买力随时间缩水。",
    "**紧急备用金**：预留3到6个月的生活费，应对突发的财务状况。"
]

# 每次随机抽取2条展示
selected_tips = random.sample(tips_pool, min(2, len(tips_pool)))
for tip in selected_tips:
    st.sidebar.markdown(tip)
    st.sidebar.write("---")

if st.sidebar.button("换一批小知识"):
    st.rerun()

# 主界面布局
st.title("🌱 综合理财助手")
st.write("规划您的财富增长，分享您的投资心得，处理日常计算。")

# 创建标签页
tab1, tab2, tab3 = st.tabs(["📈 投资增长规划器", "🧮 简易计算器", "💬 社群動態牆"])

with tab1:
    st.header("设定您的投资计划")
    
    col1, col2 = st.columns(2)
    with col1:
        init_inv = st.number_input("初始投资金额 ($)", min_value=0.0, value=1000.0, step=100.0)
        monthly_contrib = st.number_input("每月固定缴款 ($)", min_value=0.0, value=100.0, step=10.0)
    with col2:
        annual_rate = st.number_input("预计年利率 (%)", min_value=0.0, max_value=100.0, value=5.0, step=0.1)
        years = st.number_input("投资年限 (年)", min_value=1, max_value=50, value=10, step=1)
        
    calc_button = st.button("开始计算增长", type="primary")
    
    if calc_button:
        df_result = calculate_compound_interest(init_inv, monthly_contrib, annual_rate, years)
        final_balance = df_result.iloc[-1]['总资产']
        
        st.subheader("资产增长趋势")
        st.line_chart(df_result.set_index('月份'))
        
        with st.expander("查看详细数据表格"):
            st.dataframe(df_result, use_container_width=True)

with tab2:
    st.header("随手记账计算器")
    expression_input = st.text_input("请输入算式", value="", placeholder="例如: 100 + 50 * 2")
    
    if st.button("计算结果"):
        calc_result = calculate_expression(expression_input)
        st.success(f"计算结果: {calc_result}")

with tab3:
    st.header("社群動態牆")
    st.write("欢迎发表您的投资心得与大家交流。")
    
    with st.form("post_form", clear_on_submit=True):
        nickname_input = st.text_input("您的昵称 (必填)", value="匿名用户")
        title_input = st.text_input("动态标题 (可选)")
        summary_input = st.text_input("重点摘要 (可选)")
        content_input = st.text_area("详细内容")
        submit_post = st.form_submit_button("發布動態")
        
        if submit_post:
            if not content_input.strip():
                st.warning("请至少输入一些详细内容。")
            else:
                final_title = title_input if title_input.strip() else content_input[:15] + "..."
                final_summary = summary_input if summary_input.strip() else content_input[:30] + "..."
                
                new_post = {
                    "nickname": nickname_input if nickname_input.strip() else "匿名用户",
                    "title": final_title,
                    "final_summary": final_summary,
                    "content": content_input,
                    "date": pd.Timestamp.today().strftime('%Y-%m-%d')
                }
                st.session_state.posts.insert(0, new_post)
                st.success("发布成功！")

    st.divider()
    
    if not st.session_state.posts:
        st.info("目前还没有动态，快来发布第一条吧！")
    else:
        for post in st.session_state.posts:
            with st.container(border=True):
                ch1, ch2 = st.columns([3, 1])
                with ch1:
                    st.markdown(f"#### **{post['title']}**")
                with ch2:
                    st.caption(f"发布于: {post['date']}")
                
                st.markdown(f"**摘要**: {post['final_summary']}")
                
                with st.expander("阅读详细内容"):
                    st.write(post['content'])
                    st.markdown(f"*发布人: {post['nickname']}*")
