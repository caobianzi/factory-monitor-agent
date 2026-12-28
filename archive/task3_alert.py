import pandas as pd

# 1. 读取数据
df = pd.read_csv('predictive_maintenance.csv')

print("🔍 正在扫描 10,000 条生产记录...")
print("-" * 50)

# 2. 抓出“故障”数据 (Target == 1)
# 就像保安把坏人挑出来一样
faults = df[df['Target'] == 1]
print(f"🚨 发现 {len(faults)} 起机器故障！")
# 看看故障都是什么类型的
print("故障类型分布：")
print(faults['Failure Type'].value_counts())
print("-" * 50)

# 3. 抓出“耗材预警”数据 (Tool wear > 200)
warnings = df[df['Tool wear [min]'] > 200]
print(f"⚠️ 发现 {len(warnings)} 起耗材（刀具）严重磨损，需立即更换！")
print("-" * 50)

# 4. 核心步骤：把异常信息整理成一段话（准备喂给 AI）
# 我们只取前 5 个故障作为例子，避免文字太长
sample_faults = faults.head(5)[['Product ID', 'Type', 'Failure Type']]

alert_summary = f"""
今日生产异常摘要：
1. 总故障数：{len(faults)} 起。主要故障类型包括：{', '.join(faults['Failure Type'].unique())}。
2. 耗材预警数：{len(warnings)} 起（刀具磨损超过 200 分钟）。
3. 典型故障案例（部分）：
{sample_faults.to_string(index=False)}
"""

print("📝 整理好的异常情报（即将发给 AI）：")
print(alert_summary)

# 5. 把这份情报保存下来，方便后面用
with open('alert_report.txt', 'w', encoding='utf-8') as f:
    f.write(alert_summary)

print("✅ 任务 3 完成！异常情报已保存到 alert_report.txt")