import pandas as pd

# 1. 读取数据
df = pd.read_csv('predictive_maintenance.csv')

# 2. 添加“日期”列（模拟这是今天的日报数据）
# 我们统一标记为今天
df['Report_Date'] = '2026-12-28'

# 3. 核心转换：把 Target (0/1) 变成业务状态
# 逻辑：如果 Target 是 1，就是“故障”；如果是 0，就是“正常”
# 这里的 apply 函数就像流水线，把每一行数据都处理一遍
df['Machine_Status'] = df['Target'].apply(lambda x: '🔴 故障' if x == 1 else '🟢 正常')

# 4. 核心转换：把 Tool wear (刀具磨损) 变成缺料/耗材预警
# 逻辑：假设磨损超过 200分钟，刀具就快废了，需要预警（类似缺料）
df['Material_Warning'] = df['Tool wear [min]'].apply(lambda x: '⚠️ 需立即更换' if x > 200 else '✅ 库存充足')

# 5. 打印结果，只展示我们关心的业务列
print("✅ 任务 2 完成！数据已转化为业务语言。")
print("👇 看看前 10 条数据的变化：")

# 选取几列关键的展示：产品ID, 类型, 机器状态, 耗材预警, 日期
cols_to_show = ['Product ID', 'Type', 'Machine_Status', 'Material_Warning', 'Report_Date']
print(df[cols_to_show].head(10))

# 6. 做一个简单的统计（这是日报的核心！）
print("-" * 50)
print("📊 今日业务统计摘要：")
total_machines = len(df)
fault_count = len(df[df['Target'] == 1])
warning_count = len(df[df['Tool wear [min]'] > 200])

print(f"总生产批次: {total_machines}")
print(f"故障批次: {fault_count} (故障率: {fault_count/total_machines*100:.2f}%)")
print(f"需更换耗材批次: {warning_count}")
