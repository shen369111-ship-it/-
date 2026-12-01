import streamlit as st
import pandas as pd
import numpy as np

# 页面配置
st.set_page_config(page_title="综合理财助手", layout="wide")

# 初始化 session state 用于存储社群动态
if 'posts' not in st.session_state:
    st.session_state.posts = []

# 1. 复合利息计算函数
def calculate_compound_interest(out_lang, principal, monthly, rate, years, api_key):
    total = principal * ((1 + rate/100/12)**(years*12))
    for i in range(years*12 + 1):
        total += monthly * ((1 + rate/100/12)**(years*12 - i))
    return f"预测结果（已去税）：最终总金额 (total: 2f) (语言: {out_lang})"

# 2. 简易计算器功能（算术表达式解析）
def calculate_expression(expression):
    try:
        allowed_chars = set("0123456789+-*/. ()")
        if not set(expression).issubset(allowed_chars):
            return "错误：包含无效字符"
        result = eval(expression)
        return f"计算结果：{result}"
    except Exception as e:
        return "错误：无效的算式"

# 3. 辅助函数：按钮联动直接增加输入框内容
def append_symbol(symbol, current_text):
    return current_text + str(symbol)

# 4. 社群动态墙模块
def add_post(name, title, summary, content, current_feed):
    new_post = f"""
    <div style="border: 1px solid #ccc; padding: 10px; margin-bottom: 10px; border-radius: 5px;">
        <h3>{title}</h3>
        <p><strong>作者：</strong> {name}</p>
        <p>{summary}</p>
        <details>
            <summary style="color: #007bff; font-weight: bold;">阅读详细内容...</summary>
            <p>{content}</p>
        </details>
    </div>
    """
    return new_post + current_feed

# 侧边栏：复利小技巧
st.sidebar.header("💡 理财小知识")
st.sidebar.info("复利滚雪球效应：尽早投资并保持定期定额，时间会让资产呈指数级增长！")

# 主界面
st.title("綜合理財助手")

tab1, tab2, tab3 = st.tabs(["Compound Interest Planner", "简易计算器", "社群動態牆"])

with tab1:
    st.header("投资增长规划器")
    out_lang = st.selectbox("Output Language", ["Traditional Chinese", "English"])
    col1, col2 = st.columns(2)
    with col1:
        init_inv = st.number_input("Initial Investment ($)", value=1000.0)
        monthly_contrib = st.number_input("Monthly Contribution ($)", value=100.0)
    with col2:
        annual_rate = st.slider("Annual Interest Rate (%)", 0.0, 50.0, 5.0)
        years_grow = st.slider("Years to Grow", 1, 50, 10)
    
    api_key_input = st.text_input("Gemini API Key", type="password")
    calc_button = st.button("Calculate & Explain")
    output_text = st.empty()
    
    if calc_button:
        res = calculate_compound_interest(out_lang, init_inv, monthly_contrib, annual_rate, years_grow, api_key_input)
        output_text.write(res)

with tab2:
    st.header("计算器")
    expression_input = st.text_input("请输入算式", value="", placeholder="例如: 100 + 50 * 2")
    
    col_b1, col_b2, col_b3, col_b4 = st.columns(4)
    with col_b1:
        if st.button("+"): expression_input = append_symbol("+", expression_input)
        if st.button("1"): expression_input = append_symbol("1", expression_input)
    with col_b2:
        if st.button("-"): expression_input = append_symbol("-", expression_input)
        if st.button("2"): expression_input = append_symbol("2", expression_input)
    with col_b3:
        if st.button("*"): expression_input = append_symbol("*", expression_input)
        if st.button("3"): expression_input = append_symbol("3", expression_input)
    with col_b4:
        if st.button("/"): expression_input = append_symbol("/", expression_input)
        if st.button("0"): expression_input = append_symbol("0", expression_input)
        
    if st.button("计算"):
        calc_result = calculate_expression(expression_input)
        st.write(calc_result)

with tab3:
    st.header("社群動態牆")
    st.write("歡迎發表您的投資心得與大家交流。")
    
    author_name = st.text_input("您的暱稱")
    post_title = st.text_input("动态标题")
    post_summary = st.text_input("重点摘要")
    post_content = st.text_area("详细内容")
    
    feed_display = st.markdown("<h3>社群動態牆</h3>", unsafe_allow_html=True)
    current_feed_html = ""
    
    if st.button("發布動態"):
        if author_name and post_title and post_summary:
            current_feed_html = add_post(author_name, post_title, post_summary, post_content, current_feed_html)
            feed_display.markdown(current_feed_html, unsafe_allow_html=True)
            st.success("发布成功！")
        else:
            st.warning("请填写完整信息。")
