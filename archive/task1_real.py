import pandas as pd

# 1. 读取真实的工业数据
df = pd.read_csv('predictive_maintenance.csv')

# 2. 打印数据的基本信息
print("✅ 任务 1 完成！成功加载真实工业数据集。")
print(f"📊 数据规模: 共 {len(df)} 条真实生产记录，{len(df.columns)} 个字段。")
print("-" * 50)

# 3. 看看前 5 条数据长什么样
print("🔍 真实数据预览（前 5 行）：")
print(df.head())
print("-" * 50)

# 4. 看看有没有缺失值
print("⚠️ 数据缺失值检查：")
print(df.isnull().sum())