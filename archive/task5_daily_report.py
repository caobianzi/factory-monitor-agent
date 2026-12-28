from zhipuai import ZhipuAI
from my_key import API_KEY

# 1. 登录 AI
client = ZhipuAI(api_key=API_KEY)

# 2. 读取任务 3 生成的异常情报
with open('alert_report.txt', 'r', encoding='utf-8') as f:
    alert_data = f.read()

print("📖 已读取异常情报，正在让 AI 生成日报...")
print("-" * 50)

# 3. 构建专业 Prompt（这是核心！）
prompt = f"""
你是一位资深的制造业生产运营专家。请根据以下今日生产异常数据，生成一份专业的【生产日报】。

要求：
1. 用简洁、专业的商务语言
2. 包含以下模块：
   - 📊 今日生产概况（总览）
   - 🚨 异常预警（重点突出故障和耗材问题）
   - 📈 数据分析（简要分析故障分布）
   - 💡 改进建议（给出 2-3 条可落地的建议）
3. 语气要正式但不生硬，适合发给管理层

---
【今日异常数据】
{alert_data}
---

请生成日报：
"""

# 4. 调用 AI 生成日报
response = client.chat.completions.create(
    model="glm-4-flash",
    messages=[
        {"role": "user", "content": prompt}
    ]
)

# 5. 获取并打印日报
daily_report = response.choices[0].message.content

print("✅ 任务 5 完成！AI 生成的生产日报如下：")
print("=" * 60)
print(daily_report)
print("=" * 60)

# 6. 保存日报到文件
with open('daily_report.txt', 'w', encoding='utf-8') as f:
    f.write(daily_report)

print("\n📁 日报已保存到 daily_report.txt")