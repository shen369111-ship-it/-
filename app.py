import streamlit as st
import pandas as pd

# 页面配置 - 设置为宽屏模式
st.set_page_config(page_title="综合理财助手", layout="wide", initial_sidebar_state="expanded")

# 自定义 CSS 让界面更清爽美观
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
    for i in range(total_months + 1):
        data.append({'月份': dates[i].strftime('%Y-%m'), '总资产': round(balance, 2)})
        balance += monthly_contrib
        balance *= (1 + month_rate)
    
    return pd.DataFrame(data)

# 2. 简易计算器逻辑
def calculate_expression(expression):
    try:
        allowed_chars = set("0123456789+-*/. ()")
        if not set(expression).issubset(allowed_chars):
            return "错误：包含无效字符"
        result = eval(expression)
        return f"计算结果：{result}"
    except Exception:
        return "错误：无效的算式"

def append_symbol(symbol, current_text):
    return current_text + str(symbol)

# 侧边栏：理财小知识与设置
with st.sidebar:
    st.header("💡 理财小知识")
    st.info("复利滚雪球效应：尽早投资并保持定期定额，时间会让资产呈指数级增长！")
    
    st.divider()
    st.header("⚙️ 用户设置")
    nickname = st.text_input("您的暱稱 (將儲存於瀏覽器)", value="")

# 主界面标题区域
st.title("🌱 綜合理財助手")
st.write("规划您的财富增长，分享您的投资心得，处理日常计算。")

tab1, tab2, tab3 = st.tabs(["📈 投資增長規劃器", "🧮 简易计算器", "💬 社群動態牆"])

with tab1:
    st.subheader("设定您的投资计划")
    col1, col2 = st.columns(2)
    
    with col1:
        init_inv = st.number_input("初始投資金额 ($)", min_value=0.0, value=1000.0, step=100.0)
        monthly_contrib = st.number_input("每月固定缴款 ($)", min_value=0.0, value=100.0, step=50.0)
    
    with col2:
        annual_rate = st.number_input("预计年利率 (%)", min_value=0.0, max_value=100.0, value=5.0, step=0.1)
        years = st.number_input("投资年限 (年)", min_value=1, max_value=50, value=10, step=1)
    
    if st.button("开始计算增长", type="primary"):
        df_result = calculate_compound_interest(init_inv, monthly_contrib, annual_rate, years)
        
        final_balance = df_result.iloc[-1]['总资产']
        st.metric(label="预计期满总资产", value=f"${final_balance:,.2f}", delta="复利增长预期")
        
        st.subheader("资产增长趋势")
        st.line_chart(df_result.set_index('月份'))
        
        with st.expander("查看详细数据表格"):
            st.dataframe(df_result, use_container_width=True)

with tab2:
    st.subheader("随手记账计算器")
    expression_input = st.text_input("请输入算式", value="", placeholder="例如: 100 + 50 * 2")
    
    cb1, cb2, cb3, cb4 = st.columns(4)
    with cb1:
        if st.button("+"): expression_input = append_symbol("+", expression_input)
        if st.button("1"): expression_input = append_symbol("1", expression_input)
    with cb2:
        if st.button("-"): expression_input = append_symbol("-", expression_input)
        if st.button("2"): expression_input = append_symbol("2", expression_input)
    with cb3:
        if st.button("*"): expression_input = append_symbol("*", expression_input)
        if st.button("3"): expression_input = append_symbol("3", expression_input)
    with cb4:
        if st.button("/"): expression_input = append_symbol("/", expression_input)
        if st.button("0"): expression_input = append_symbol("0", expression_input)
        
    if st.button("计算结果"):
        calc_result = calculate_expression(expression_input)
        st.success(calc_result)

with tab2:
    st.subheader("随手记账计算器")
    expression_input = st.text_input("请输入算式", value="", placeholder="例如: 100 + 50 * 2")
    
    cb1, cb2, cb3, cb4 = st.columns(4)
    with cb1:
        if st.button("+"): expression_input = append_symbol("+", expression_input)
        if st.button("1"): expression_input = append_symbol("1", expression_input)
    with cb2:
        if st.button("-"): expression_input = append_symbol("-", expression_input)
        if st.button("2"): expression_input = append_symbol("2", expression_input)
    with cb3:
        if st.button("*"): expression_input = append_symbol("*", expression_input)
        if st.button("3"): expression_input = append_symbol("3", expression_input)
    with cb4:
        if st.button("/"): expression_input = append_symbol("/", expression_input)
        if st.button("0"): expression_input = append_symbol("0", expression_input)
        
    if st.button("计算结果"):
        calc_result = calculate_expression(expression_input)
        st.success(calc_result)

with tab3:
    st.subheader("社群動態牆")
    st.write("歡迎發表您的投資心得與大家交流。")
    
    with st.form("post_form", clear_on_submit=True):
        post_title = st.text_input("动态标题 (可选)")
        post_summary = st.text_input("重点摘要 (可选)")
        post_content = st.text_area("详细内容")
        submit_post = st.form_submit_button("發布動態")
        
        if submit_post:
            if nickname and post_content:
                final_title = post_title.strip() if post_title.strip() else f"{nickname} 的理财分享"
                final_summary = post_summary.strip() if post_summary.strip() else (post_content[:30] + '...' if len(post_content) > 30 else post_content)
                
                new_post = {
                    "author": nickname,
                    "title": final_title,
                    "summary": final_summary,
                    "content": post_content,
                    "date": pd.Timestamp.today().strftime('%Y-%m-%d')
                }
                st.session_state.posts.insert(0, new_post)
                st.success("发布成功！")
            else:
                st.warning("请至少确保填写了昵称和详细内容。")

    st.divider()
    
    if not st.session_state.posts:
        st.info("目前还没有动态，快来发布第一条吧！")
    else:
        for post in st.session_state.posts:
            with st.container(border=True):
                ch1, ch2 = st.columns([3, 1])
                ch1.markdown(f"#### {post['title']}")
                ch2.caption(f"📅 {post['date']}")
                st.markdown(f"**摘要：** {post['summary']}")
                if post['content']:
                    with st.expander("阅读详细内容"):
                        st.write(post['content'])
                st.caption(f"✍️ 发布人: {post['author']}")
