from zhipuai import ZhipuAI
from my_key import API_KEY
import pandas as pd

client = ZhipuAI(api_key=API_KEY)

df = pd.read_csv('data/predictive_maintenance.csv')
total = len(df)


faults = df[df['Target'] == 1]
warnings = df[df['Tool wear [min]'] > 200]
fault_count = len(faults)
# 用真实计算填补v1的占位符：良品达成率 = (总-故障)/总
good_rate = (total - fault_count) / total * 100

top_faults = faults['Failure Type'].value_counts().head(3)
fault_dist = "、".join([f"{k}({v}起)" for k, v in top_faults.items()])


alert_data = f"""今日生产异常摘要（真实脱敏工业数据）：
- 报告日期：2026-12-28
- 总生产批次：{total} 批
- 良品达成率：{good_rate:.2f}%（即产能/质量综合达成）
- 故障批次：{fault_count} 起，故障率 {fault_count/total*100:.2f}%
- 故障类型TOP3：{fault_dist}
- 耗材（刀具）严重磨损预警：{len(warnings)} 起（磨损>200分钟，需立即更换）
"""
print("📖 异常情报已生成：\n", alert_data)


prompt = f"""你是资深制造业生产运营专家。请根据以下真实生产异常数据，生成一份【生产日报】。
要求：1.商务专业语言；2.包含 生产概况/异常预警/数据分析/改进建议 四个模块；
3.改进建议给2-3条可落地措施；4.语气正式，适合发管理层。
【数据】
{alert_data}
请生成日报："""

response = client.chat.completions.create(
    model="glm-4-flash",
    messages=[{"role": "user", "content": prompt}]
)
report = response.choices[0].message.content

print("=" * 60)
print("✅ 一键运行成功！最终生产日报：\n")
print(report)

with open('output/daily_report_final.txt', 'w', encoding='utf-8') as f:
    f.write(report)
print("\n📁 已保存到 daily_report_final.txt")
