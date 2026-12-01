import streamlit as st
import pandas as pd
import numpy as np

# 页面配置
st.set_page_config(page_title="综合理财助手", layout="wide")

# 初始化 session state 用于存储社群动态
if 'posts' not in st.session_state:
    st.session_state.posts = []

# 复合利息计算函数
def calculate_compound_interest(init_inv, monthly_contrib, annual_rate, years):
    month_rate = annual_rate / 12 / 100
    total_months = years * 12
    balance = init_inv
    dates = pd.date_range(start=pd.Timestamp.today(), periods=total_months+1, freq='ME')
    
    data = []
    for i in range(total_months + 1):
        data.append({'月份': dates[i].strftime('%Y-%m'), '总资产': round(balance, 2)})
        balance += monthly_contrib
        balance *= (1 + month_rate)
    
    return pd.DataFrame(data)

# 侧边栏：复利小技巧与设置
st.sidebar.header("理财小知识")
st.sidebar.info("💡 复利滚雪球效应：尽早投资并保持定期定额，时间会让资产呈指数级增长！")

st.sidebar.header("用户设置")
nickname = st.sidebar.text_input("您的暱稱 (將儲存於瀏覽器)", value="")

# 主界面
st.title("# 綜合理財助手")
tab1, tab2 = st.tabs(["Compound Interest Planner", "社群動態牆"])

with tab1:
    st.header("投資增長規劃器")
    col1, col2 = st.columns(2)
    
    with col1:
        init_inv = st.number_input("初始投資金额", min_value=0.0, value=1000.0, step=100.0)
        monthly_contrib = st.number_input("每月固定缴款", min_value=0.0, value=100.0, step=50.0)
    
    with col2:
        annual_rate = st.number_input("预计年利率 (%)", min_value=0.0, max_value=100.0, value=5.0, step=0.1)
        years = st.number_input("投资年限 (年)", min_value=1, max_value=50, value=10, step=1)
    
    if st.button("计算增长"):
        df_result = calculate_compound_interest(init_inv, monthly_contrib, annual_rate, years)
        st.subheader("预测结果")
        st.line_chart(df_result.set_index('月份'))
        st.write("详细数据预览：", df_result.head())

with tab2:
    st.header("社群動態牆")
    st.write("歡迎發表您的投資心得與大家交流。")
    
    # 发布动态区域
    with st.form("post_form"):
        post_title = st.text_input("动态标题 (可选)")
        post_summary = st.text_input("重点摘要 (可选)")
        post_content = st.text_area("详细内容")
        submit_post = st.form_submit_button("發布動態")
        
        if submit_post:
            if nickname and post_content:
                # 自动生成缺失的标题和摘要
                final_title = post_title.strip() if post_title.strip() else f"{nickname} 的理财分享"
                final_summary = post_summary.strip() if post_summary.strip() else (post_content[:30] + '...' if len(post_content) > 30 else post_content)
                
                new_post = {
                    "author": nickname,
                    "title": final_title,
                    "summary": final_summary,
                    "date": pd.Timestamp.today().strftime('%Y-%m-%d')
                }
                st.session_state.posts.insert(0, new_post)
                st.success("发布成功！")
            else:
                st.warning("请至少确保填写了昵称和详细内容。")

    # 显示动态列表
    st.divider()
    st.subheader("最新动态")
    if not st.session_state.posts:
        st.info("目前还没有动态，快来发布第一条吧！")
    else:
        for post in st.session_state.posts:
            with st.container(border=True):
                st.markdown(f"#### {post['title']}")
                st.markdown(f"**摘要：** {post['summary']}")
                st.caption(f"发布人: {post['author']} | 日期: {post['date']}")

    
