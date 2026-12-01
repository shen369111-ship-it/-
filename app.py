import gradio as gr
import pandas as pd
import numpy as npy

# 1. 複利計算功能
def compound_interest(out_lang, principal, monthly, rate, years, api_key):
    total = principal * ((1 + (rate/100/12))**(years*12))
    for i in range(1, years*12 + 1):
        total += monthly * ((1 + (rate/100/12))**(years*12 - i))
    return f"預測結果 (已生成): 最終總金額 {total:.2f} (語言: {out_lang})"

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

# 輔助函式：按鈕點擊後將符號附加到輸入框
def append_symbol(symbol, current_text):
    return (current_text if current_text else "") + str(symbol)

# 3. 動態牆貼文功能 (標題與摘要改為選填)
def add_post(name, title, summary, content, current_feed):
    if not name or not content:
        return current_feed

    display_title = f"：{title}" if title else ""
    summary_section = f'<p style="color: #666; font-style: italic; margin-bottom: 10px;">📌 摘要：{summary}</p>' if summary else ""

    new_post = f"""
    <div style="border: 1px solid #ddd; padding: 15px; border-radius: 8px; margin-bottom: 15px; background-color: #f9f9f9;">
        <h3 style="margin: 0 0 10px 0; color: #333;">✍️ {name}{display_title}</h3>
        {summary_section}
        <details>
            <summary style="color: #ff7700; cursor: pointer; font-weight: bold;">點擊閱讀詳細內容...</summary>
            <div style="margin-top: 10px; padding-top: 10px; border-top: 1px dashed #ccc; white-space: pre-wrap;">
                {content}
            </div>
        </details>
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
            return "數據格式錯誤：請確保包含 'Return' (報酬率) 欄位。", None

        summary = f"""
        ### 📊 數據統計摘要
        - **總筆數**: {len(df)}
        - **平均報酬率**: {df['Return'].mean():.2f}%
        - **最大單笔報酬**: {df['Return'].max():.2f}%
        - **最小單笔報酬**: {df['Return'].min():.2f}%
        """

        # 簡單的盈虧分佈圖
        plot = gr.LinePlot(df, x="Date", y="Return", title="歷史報酬率趨勢圖")

        return summary, df
    except Exception as e:
        return f"分析失敗: {str(e)}", None

with gr.Blocks() as demo:
    gr.Markdown("# 綜合理財助手")

    # 第一個分頁：複利計算器
    with gr.Tab("Compound Interest Planner"):
        out_lang = gr.Dropdown(choices=["Traditional Chinese", "English"], label="Output Language", value="Traditional Chinese")
        init_inv = gr.Number(value=1000, label="Initial Investment ($)")
        monthly_contrib = gr.Number(value=200, label="Monthly Contribution ($)")
        annual_rate = gr.Slider(minimum=0, maximum=20, value=7, label="Annual Interest Rate (%)")
        years_grow = gr.Slider(minimum=1, maximum=50, value=10, label="Years To Grow")

        coach_btn = gr.Button("Ask the AI Financial Coach")
        api_key_input = gr.Textbox(label="Gemini API Key", type="password")

        calc_explain_btn = gr.Button("Calculate & Explain", variant="primary")
        output_text = gr.Textbox(label="預測結果")

        calc_explain_btn.click(compound_interest, inputs=[out_lang, init_inv, monthly_contrib, annual_rate, years_grow, api_key_input], outputs=output_text)

    # 第二個分頁：升級版計算機 (帶快捷按鈕)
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

        calc_btn.click(calculate_expression, inputs=[expression_input], outputs=calc_output)

    # 第三個分頁：頂部跑馬燈 + 底部靜態文章
    with gr.Tab("理财技巧"):
        gr.HTML("""
        <div style="overflow: hidden; white-space: nowrap; font-size: 18px; font-weight: bold; color: #333; margin-bottom: 20px;">
            <style>
                @keyframes marquee {
                    0% { transform: translateX(100%); }
                    100% { transform: translateX(-100%); }
                }
                .rolling-text {
                    display: inline-block;
                    animation: marquee 10s linear infinite;
                }
                .rolling-text:hover { animation-play-state: pause; }
            </style>
            <div class="rolling-text">
                📈 💡 滾動公告：善用複利效應，讓時間成為你最好的資產！ --- 💰 風險控管：定期定額，分散投資風險。 ---
            </div>
        </div>
        """)
        gr.Markdown("""
        ## 📖 深度理財專欄：複利與資產配置的核心觀念
        ### 1. 時間與複利的威力
        複利被譽為世界第八大奇跡。當你的投資收益能夠繼續產生收益時，財富會呈現指數級增長。
        ### 2. 定期定額平攤成本
        透過定期定額策略，有效分散單筆投資的擇時風險。
        """)

    # 第四個分頁：投資數據分析 (新增)
    with gr.Tab("投資數據分析"):
        gr.Markdown("## 📊 個人投資績效分析")
        with gr.Row():
            with gr.Column():
                csv_file = gr.File(label="上傳 CSV 數據文件 (需含 Date, Return 欄位)")
                data_input = gr.Textbox(label="或直接貼上 CSV 文本", placeholder="Date,Return\n2023-01-01,0.05\n2023-01-02,-0.02", lines=5)
                analyze_btn = gr.Button("開始分析", variant="primary")
            with gr.Column():
                analysis_result = gr.Markdown("請上傳數據並點擊分析。")
        data_display = gr.DataFrame(label="數據預覽")

        analyze_btn.click(analyze_investment, inputs=[csv_file, data_input], outputs=[analysis_result, data_display])

    # 第五個分頁：創作者專區 (選填欄位優化 + 本地記憶暱稱)
    with gr.Tab("創作者專區"):
        gr.Markdown("## 💬 理財朋友圈")
        with gr.Row():
            with gr.Column(scale=1):
                author_name = gr.Textbox(label="你的暱稱", placeholder="輸入後將自動保存")
                post_title = gr.Textbox(label="文章標題 (選填)")
                post_summary = gr.Textbox(label="一鍵摘要 (選填)")
                post_content = gr.Textbox(label="發布內容 (支援長短文)", lines=6)
                submit_post = gr.Button("發布動態", variant="primary")
            with gr.Column(scale=2):
                feed_display = gr.HTML("<h3>最新動態</h3><p>目前還沒有人發文，快來搶頭香吧！</p>")

        author_name.change(None, None, None, js="""
            (name) => {
                if (name) {
                    localStorage.setItem('finance_app_nickname', name);
                }
            }
        """)

        demo.load(None, None, post_content, js="""
            () => {
                const savedName = localStorage.getItem('finance_app_nickname');
                if (savedName) {
                    const el = document.querySelector('input[aria-label="你的暱稱"]');
                    if (el) {
                        el.value = savedName;
                        el.dispatchEvent(new Event('input'));
                    }
                }
            }
        """)

        submit_post.click(add_post, inputs=[author_name, post_title, post_summary, post_content, feed_display], outputs=feed_display)

demo.launch()
