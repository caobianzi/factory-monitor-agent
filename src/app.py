import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import re
import streamlit as st
import pandas as pd
from zhipuai import ZhipuAI
import html as _html
try:
    API_KEY = st.secrets["API_KEY"]     
except KeyError:
    from my_key import API_KEY         


def inline_format(text):
    """处理行内样式：加粗、斜体、删除线、行内代码"""
    # 1. 先转义 HTML 特殊字符，防止显示错误
    text = _html.escape(text)
    
    # 2. 行内代码 `text` (最先处理，避免被其他符号干扰)
    text = re.sub(r'`(.*?)`', r'<code style="background:#f4f4f4; padding:2px 4px; border-radius:3px; font-family:monospace;">\1</code>', text)
    
    # 3. 加粗 **text**
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    
    # 4. 斜体 *text* (注意排除已经被加粗的)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<i>\1</i>', text)
    
    # 5. 删除线 ~~text~~
    text = re.sub(r'~~(.*?)~~', r'<s style="text-decoration: line-through; color: #999;">\1</s>', text)
    
    return text

def md_to_html(md_text):
    """处理块级样式：标题、列表、引用、分割线等"""
    out = []
    in_ul = False      # 是否在无序列表中
    in_ol = False      # 是否在有序列表中
    in_blockquote = False # 是否在引用中

    for line in md_text.split('\n'):
        s = line.rstrip()

        # --- 分割线 ---
        if s == '---':
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            out.append('<hr style="border:0; border-top:1px solid #eee; margin:20px 0;">')
            continue

        # --- 三级标题 ---
        if s.startswith('### '):
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            out.append(f'<h3 style="color:#555; margin-top:20px; font-size:1.1em;">{_html.escape(s[4:])}</h3>')
            
        # --- 二级标题 ---
        elif s.startswith('## '):
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            out.append(f'<h2 style="color:#e74c3c; margin-top:30px;">{_html.escape(s[3:])}</h2>')
            
        # --- 一级标题 ---
        elif s.startswith('# '):
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            out.append(f'<h1 style="color:#2c3e50; border-bottom:2px solid #eee; padding-bottom:10px;">{_html.escape(s[2:])}</h1>')
            
        # --- 引用 > ---
        elif s.startswith('> '):
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if not in_blockquote: 
                out.append('<blockquote style="border-left:4px solid #ddd; margin:10px 0; padding-left:15px; color:#666; background:#f9f9f9;">'); 
                in_blockquote = True
            out.append(f'<p>{inline_format(s[2:])}</p>')
            
        # --- 无序列表 - 或 * ---
        elif s.startswith('- ') or s.startswith('* '):
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            if not in_ul: out.append('<ul style="margin:10px 0; padding-left:20px;">'); in_ul = True
            out.append(f'<li style="margin:5px 0;">{inline_format(s[2:])}</li>')
            
        # --- 有序列表 1. ---
        elif re.match(r'^\d+\.\s', s):
            if in_ul: out.append('</ul>'); in_ul = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            if not in_ol: out.append('<ol style="margin:10px 0; padding-left:20px;">'); in_ol = True
            content = re.sub(r'^\d+\.\s', '', s) # 去掉开头的数字
            out.append(f'<li style="margin:5px 0;">{inline_format(content)}</li>')
            
        # --- 空行 ---
        elif not s:
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            out.append('<br>')
            
        # --- 普通段落 ---
        else:
            if in_ul: out.append('</ul>'); in_ul = False
            if in_ol: out.append('</ol>'); in_ol = False
            if in_blockquote: out.append('</blockquote>'); in_blockquote = False
            out.append(f'<p style="margin:10px 0; line-height:1.6;">{inline_format(s)}</p>')

    # 关闭所有未关闭的标签
    if in_ul: out.append('</ul>')
    if in_ol: out.append('</ol>')
    if in_blockquote: out.append('</blockquote>')

    # 整体 CSS 样式
    css = ("<style>body{font-family:'Microsoft YaHei',sans-serif;max-width:800px;"
           "margin:40px auto;line-height:1.8;color:#333;}"
           "h1{color:#2c3e50;border-bottom:2px solid #eee;padding-bottom:10px;}"
           "h2{color:#e74c3c;margin-top:30px;}"
           "h3{color:#34495e;margin-top:20px;}"
           "li{margin:5px 0;}"
           "p{margin:10px 0;}</style>")
           
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'>{css}</head><body>{''.join(out)}</body></html>"

client = ZhipuAI(api_key=API_KEY)
st.set_page_config(page_title="车间生产日报智能体", layout="wide")

# ===== 顶部：标题 + 数据上传 =====
st.title("🏭 制造业生产监控智能体")
uploaded = st.sidebar.file_uploader("📥 上传今日数据 CSV", type=["csv"])
if uploaded is not None:
    df_full = pd.read_csv(uploaded)
    st.sidebar.success("已加载上传数据")
else:
    df_full = pd.read_csv("data/predictive_maintenance.csv")
    st.sidebar.info("未上传，使用默认数据")

# ===== 第一部分：数据查询区 =====
st.header("📊 数据查询")

# 筛选器
st.sidebar.header("🔍 分类筛选")
status = st.sidebar.selectbox("查看范围", ["全部", "🚨 仅故障", "⚠️ 仅耗材预警", "🟢 仅正常"])
types = st.sidebar.multiselect("产品线", sorted(df_full["Type"].unique()), default=sorted(df_full["Type"].unique()))
ftypes = st.sidebar.multiselect("故障类型", sorted(df_full["Failure Type"].dropna().unique()))
pid = st.sidebar.text_input("按 Product ID 搜索", "")

# 应用筛选
df_view = df_full[df_full["Type"].isin(types)].copy()
if status == "🚨 仅故障":
    df_view = df_view[df_view["Target"] == 1]
elif status == "⚠️ 仅耗材预警":
    df_view = df_view[df_view["Tool wear [min]"] > 200]
elif status == "🟢 仅正常":
    df_view = df_view[(df_view["Target"] == 0) & (df_view["Tool wear [min]"] <= 200)]
if ftypes:
    df_view = df_view[df_view["Failure Type"].isin(ftypes)]
if pid:
    df_view = df_view[df_view["Product ID"].astype(str).str.contains(pid, case=False)]

# 指标卡
n_total = len(df_full)
n_fault = len(df_full[df_full["Target"] == 1])
c1, c2, c3 = st.columns(3)
c1.metric("筛选后条数", f"{len(df_view)}")
c2.metric("良品达成率(全量)", f"{(n_total-n_fault)/n_total*100:.2f}%")
c3.metric("故障率(全量)", f"{n_fault/n_total*100:.2f}%")

# 标签页：明细 / 统计 / 导出
tab1, tab2, tab3= st.tabs(["📋 明细数据", "📈 分类统计","🤖 AI 日报生成"])

with tab1:
    st.caption("可滚动查看全部筛选结果")
    st.dataframe(df_view, use_container_width=True, height=420)
    st.markdown("把当前筛选结果**一键下载成 CSV**：")
    csv_bytes = df_view.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ 下载筛选结果 CSV", data=csv_bytes,
                       file_name="filtered_data.csv", mime="text/csv")

with tab2:
    import plotly.express as px
        
    st.markdown("### 📊 多维度分析中心")
    
# ===== 第一部分：关键指标统计 =====

    st.subheader("1️⃣  故障类型分布")
    st.caption("只看故障样本，按故障类型分色")
        
    df_fault = df_view[df_view["Target"] == 1].copy()
    df_fault = df_fault[df_fault["Failure Type"] != "No Failure"]
        
    if len(df_fault) == 0:
        st.info("当前筛选无故障记录")
    else:
        fig2 = px.scatter(
            df_fault,
            x="Tool wear [min]",
            y="Process temperature [K]",
            color="Failure Type",
            title="故障样本分布：刀具磨损 vs 过程温度",
            labels={"Tool wear [min]": "刀具磨损 (分钟)", "Process temperature [K]": "过程温度 (K)"},
            color_discrete_map={
                "Power Failure": "#E74C3C",           # 红色
                "Tool Wear Failure": "#F39C12",       # 橙色
                "Overstrain Failure": "#9B59B6",      # 紫色
                "Heat Dissipation Failure": "#3498DB" # 蓝色
            },
            opacity=0.8, size_max=10
        )

        fig3 = px.scatter(
            df_fault,
            x="Torque [Nm]",
            y="Rotational speed [rpm]",
            color="Failure Type",
            title="故障样本分布：扭矩 vs 转速",
            labels={"Torque [Nm]": "扭矩 (Nm)","Rotational speed [rpm]": "转速 (rpm)"},
            color_discrete_map={
                "Power Failure": "#E74C3C",           # 红色
                "Tool Wear Failure": "#F39C12",       # 橙色
                "Overstrain Failure": "#9B59B6",      # 紫色
                "Heat Dissipation Failure": "#3498DB" # 蓝色
            },
            opacity=0.8,size_max=10
        )

        fig2.add_vline(x=200, line_dash="dash", line_color="red",
                        annotation_text="⚠️ 磨损预警线 (200min)", annotation_position="top right")
            
        fig2.update_layout(height=450, margin=dict(l=0, r=0, t=50, b=0))
        st.plotly_chart(fig2, use_container_width=True)
        st.info("👆 **怎么看？** 紫色点（Overstrain）和橙色点（Tool Wear）密集分布在磨损>200min区域，说明**刀具寿命耗尽是过载故障的直接诱因**；蓝色点（Heat Dissipation）散布在低磨损区，说明**散热故障与刀具无关，需单独监控冷却系统**。")
        fig3.add_vline(x=50, line_dash="dash", line_color="orange", 
                           annotation_text="⚠️ 高扭矩预警线 (50Nm)", annotation_position="top right")
            
        fig3.update_layout(height=450, margin=dict(l=0, r=0, t=50, b=0))
        st.plotly_chart(fig3, use_container_width=True)
            
        st.info("👆 **怎么看？** 红色点（Power Failure）呈**L型分布**——左上角（低扭矩高转速）是电机飞车，右下角（高扭矩低转速）是电机堵转；紫色点（Overstrain）集中在扭矩>50Nm区域，说明**设备长期超负荷运转**。")
    
    
# ===== 第二部分：维度选择器 =====
    st.subheader("2️⃣ 关键指标统计（按产品线分组）")
        
    # 计算各产品线的关键指标均值
    stats = df_view.groupby("Type").agg({
        "Torque [Nm]": ["mean", "max", "min"],
        "Rotational speed [rpm]": ["mean", "max", "min"],
        "Air temperature [K]": ["mean", "max"],
        "Process temperature [K]": ["mean", "max"],
        "Tool wear [min]": ["mean", "max"]
    }).round(2)
        
    # 简化列名（去掉多级索引）
    stats.columns = [f"{col[0]}_{col[1]}" for col in stats.columns]
    stats = stats.reset_index()
        
    # 用 Streamlit 的 dataframe 展示（可滚动、可排序）
    st.dataframe(stats, use_container_width=True, height=200)
        
    st.caption("💡 说明：对比各产品线的扭矩、转速、温度等指标，找出异常值。")
        
    st.divider()


# ===== 第三部分：故障根因分析（保留）=====
    
    st.subheader("3️⃣ 自定义维度对比")
        
    # 让用户选 X/Y 轴
    available_dims = ["Tool wear [min]", "Torque [Nm]", "Rotational speed [rpm]", 
                        "Air temperature [K]", "Process temperature [K]"]
        
    col_x, col_y = st.columns(2)
    with col_x:
        x_dim = st.selectbox("X 轴维度", available_dims, index=0)
    with col_y:
        y_dim = st.selectbox("Y 轴维度", available_dims, index=1)
        
    # 画散点图（全部数据，按状态分色）
    df_plot = df_view.copy()
    df_plot["状态"] = df_plot["Target"].apply(lambda x: "故障" if x == 1 else "正常")
        
    fig = px.scatter(
        df_plot,
        x=x_dim,
        y=y_dim,
        color="状态",
        color_discrete_map={"正常": '#2ECC71', "故障": '#E74C3C'},
        title=f"{x_dim} vs {y_dim}：故障分布",
        opacity=0.6
    )
        
    fig.update_layout(height=450, margin=dict(l=0, r=0, t=50, b=0))
    st.plotly_chart(fig, use_container_width=True)
        
    st.divider()


        
    
with tab3:
    st.header("🤖 AI 生产日报生成")
    st.caption("基于全量数据生成专业日报，可在线编辑后保存")

    if st.button("📝 生成今日生产日报", type="primary"):
        faults = df_full[df_full["Target"] == 1]
        warns = df_full[df_full["Tool wear [min]"] > 200]
        top = faults["Failure Type"].value_counts().head(3)
        dist = "、".join([f"{k}({v}起)" for k, v in top.items()])
        alert = f"""今日生产异常摘要（真实脱敏工业数据）：
    - 报告日期：2026-12-28
    - 总批次：{n_total} | 良品达成率：{(n_total-n_fault)/n_total*100:.2f}%
    - 故障：{n_fault} 起({n_fault/n_total*100:.2f}%) | 耗材预警：{len(warns)} 起
    - 故障 TOP3：{dist}"""
        prompt = f"""你是资深制造业运营专家，据以下数据生成【生产日报】，含 概况/预警/分析/建议 四模块，建议 2-3 条可落地，语气正式。
    【数据】{alert}
    请生成："""
        r = client.chat.completions.create(model="glm-4-flash",
            messages=[{"role": "user", "content": prompt}])
        st.session_state["report"] = r.choices[0].message.content
        st.success("✅ 日报已生成，可在下方编辑")

    
        
    if "report" in st.session_state:
        st.divider()
            
            
        st.subheader("最终效果预览")
            
            
        st.markdown(st.session_state["report"]) 
            
        st.divider()
            
            
        with st.expander("✏️ 点击展开：进入编辑模式（修改内容）", expanded=False):
            
            st.markdown("""
**📝 Markdown 语法速查（直接在文本框输入左侧符号即可生效）：**
| 想要效果 | 输入方式 | 实际输入示例 |
| :--- | :--- | :--- |
| **大标题** | `# ` | `# 生产日报` |
| **中标题** | `## ` | `## 一、概况` |
| **小标题** | `### ` | `### 1. 故障详情` |
| **无序列表** | `- ` | `- 散热故障:112起` |
| **有序列表** | `1. ` | `1. 加强设备维护` |
| **加粗** | `**文字**` | `**故障率 3.39%**` |
| *斜体* | `*文字*` | `*仅供参考*` |
| ~~删除线~~ | `~~文字~~` | `~~旧版流程~~` |
| > 引用提示 | `> 文字` | `> 注意排查供电系统` |
| `高亮代码` | `` `文字` `` | `` `Target=1` `` |
| 分割线 | `---` | `---` |
            """)
                
            edited = st.text_area("修改内容：", value=st.session_state["report"], height=600)
                
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("💾 保存修改并刷新预览"):
                    st.session_state["report"] = edited
                    st.rerun() 
            with col2:
                if st.button("💾 保存到文件"):
                    with open("output/daily_report_final.txt", "w", encoding="utf-8") as f:
                        f.write(edited)
                    st.success("已保存到 output 文件夹")

        st.divider()
            
           
        st.subheader("💾 传递与分享")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**📄 导出 HTML 文件**")
            st.download_button(
                "⬇️ 下载 .html 文件",
                data=md_to_html(st.session_state["report"]).encode("utf-8"),
                file_name="production_report.html",
                mime="text/html"
            )
           

        with c2:
            st.markdown("**📋 快速复制**")
           
                
            # 额外提供一个纯文本下载，方便粘贴
            st.download_button(
                "⬇️ 下载纯文本 .txt",
                data=st.session_state["report"],
                file_name="production_report.txt",
                mime="text/plain"
            )

       
