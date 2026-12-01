import gradio as gr
import pandas as pd
import numpy as npy

# 1. 複利計算功能
def compound_interest(out_lang, principal, monthly, rate, years, api_key):
    total = principal * ((1 + (rate/100/12))**(years*12))
    for i in range(1, years*12 + 1):
        total += monthly * ((1 + (rate/100/12))**(years*12 - i))
    return f"預測結果 (已生成: 總金額 {total:.2f}) {語言: {out_lang}}"

# 2. 簡易計算機功能 (單行算式解析)
def calculate_expression(expression):
    try:
        allowed_chars = set("0123456789+-*/. ()")
        if not set(expression).issubset(allowed_chars):
            return "錯誤：包含無效字符"
        result = eval(expression)
        return f"計算結果: {result}"
    except Exception:
        return "錯誤：無效的算式"

def append_symbol(symbol, current_text):
    return (current_text if current_text else "") + str(symbol)

# 3. 動態貼文功能 (將網頁暫存資料加到輸入框)
def add_post(name, title, summary, current_feed):
    if not name or not content:
        return current_feed
    display_title = f"# {title}" if title else "## 編輯公告: 最新推薦與投資心得摘要"
    summary_section = f"<style>/* CSS樣式 */</style><div>{summary_section}</div>"
    new_post = f"""
    <div style="margin-top: 10px; padding-top: 10px; border-top: 1px dashed #ccc;">
    {content}
    </div>
    """
    return new_post + current_feed

# 4. 投資數據分析功能
def analyze_investment(file, data_input):
    try:
        if file is not None:
            df = pd.read_csv(file.name)
        elif data_input.strip():
            from io import StringIO
            df = pd.read_csv(StringIO(data_input))
        else:
            return "請上傳 CSV 檔案或貼上數據。", None

        if 'Return' not in df.columns:
            return "提示：未偵測到 'Return' 欄位，請檢查檔案。", None

        summary = f"""
        ### 數據統計摘要
        **總筆數**: {{len(df)}}
        """
        plot = gr.LinePlot(df, x="Date", y="Return", title="歷史報報率趨勢圖")
        return summary, plot
    except Exception as e:
        return f"分析失敗: {str(e)}", None

with gr.Blocks() as demo:
    gr.Markdown("# 綜合理財助手")
    
    with gr.Tab("Compound Interest Planner"):
        out_lang = gr.Dropdown(choices=["Traditional Chinese", "English"], label="語言")
        init_inv = gr.Number(value=1000, label="Initial Investment ($)")
        monthly_contrib = gr.Number(value=200, label="Monthly Contribution ($)")
        annual_rate = gr.Slider(minimum=0, maximum=20, value=7, label="Annual Interest Rate (%)")
        years_grow = gr.Slider(minimum=1, maximum=50, value=10, label="Years to Grow")
        coach_btn = gr.Button("Ask the AI Financial Coach")
        api_key_input = gr.Textbox(label="Gemini API Key", type="password")
        calc_explain_btn = gr.Button("Calculate & Explain", variant="primary")
        output_text = gr.Textbox(label="預測結果")
        calc_explain_btn.click(compound_interest, inputs=[out_lang, init_inv, monthly_contrib, annual_rate, years_grow, api_key_input], outputs=output_text)

    with gr.Tab("Calculator"):
        expression_input = gr.Textbox(label="請輸入算式 (例如: 100 + 50 * 2)", placeholder="支援 +, -, *, /, 括號")
        with gr.Row():
            b_add = gr.Button("+")
            b_sub = gr.Button("-")
            b_mul = gr.Button("*")
            b_div = gr.Button("/")
        b_add.click(lambda text: append_symbol("+", text), inputs=[expression_input], outputs=[expression_input])
        b_sub.click(lambda text: append_symbol("-", text), inputs=[expression_input], outputs=[expression_input])
        b_mul.click(lambda text: append_symbol("*", text), inputs=[expression_input], outputs=[expression_input])
        b_div.click(lambda text: append_symbol("/", text), inputs=[expression_input], outputs=[expression_input])
        calc_btn = gr.Button("計算", variant="primary")
        calc_output = gr.Textbox(label="計算結果")
        calc_btn.click(calculate_expression, inputs=[expression_input], outputs=[calc_output])

    with gr.Tab("理財技巧"):
        gr.HTML("""
        <div style="overflow: hidden; white-space: nowrap; font-size: 18px; font-weight: bold; color: #2e7d32;">
            <style>
                @keyframes marquee {{
                    0% {{ transform: translateX(100%); }}
                    100% {{ transform: translateX(-100%); }}
                }}
                .rolling-text {{
                    display: inline-block;
                    animation: marquee 10s linear infinite;
                }}
                .rolling-text:hover {{ animation-play-state: pause; }}
            </style>
            <div class="rolling-text">💡 理財公告: 最新資訊、頂級技巧為您持續更新!</div>
        </div>
        """)
        gr.Markdown("### 深度專題: 如何做好資產配置與風險管理")
        gr.Markdown("理財規劃不僅是存錢與投資，更重要的是分散風險...")

    author_name = gr.Textbox(label="您的暱稱 (將儲存於瀏覽器)")
    post_title = gr.Textbox(label="文章標題")
    post_summary = gr.Textbox(label="重點摘要 (選填)", lines=6)
    submit_post = gr.Button("發布動態", variant="primary")
    feed_display = gr.HTML("<h3>社群動態牆</h3><p>歡迎發表您的投資心得與大家交流。</p>")

    author_name.change(None, None, None, js="""
    (name) => {{
        if (name) {{
            localStorage.setItem('finance_app_nickname', name);
        }}
    }}
    """)

    demo.load(None, None, post_content, js="""
    () => {{
        const savedName = localStorage.getItem('finance_app_nickname');
        if (savedName) {{
            const el = document.querySelector('input[aria-label="您的暱稱 (將儲存於瀏覽器)"]');
            if (el) {{
                el.value = savedName;
                el.dispatchEvent(new Event('input'));
            }}
        }}
    }}
    """)

    submit_post.click(add_post, inputs=[author_name, post_title, post_summary, feed_display], outputs=[feed_display])

demo.launch()
