# 制造业生产监控智能体（v3）

## 项目背景
面向制造业"产能日报 + 缺料/异常预警"场景，构建端到端 AI 智能体，
实现 数据接入 → 清洗计算 → 异常提取 → 大模型日报生成 的自动化闭环。

## 数据源
Kaggle 公开真实工业数据 AI4I 2020（10000 条产线记录），
字段映射：Target→故障/良率，Tool wear→耗材/缺料预警。

## 技术栈
Python / Pandas（取数+清洗） / 智谱GLM-4-flash（分析+生成）

## 运行方式
pip install pandas zhipuai sniffio
配置 my_key.py 后运行 main.py

## 交付物
- 异常情报 alert_report.txt
- 生产日报 daily_report_final.txt
- 可演示脚本 main.py

## 迭代记录
v1：跑通全链路，发现总产量字段缺失（占位符）
v2：用 (总-故障)/总 反推良品达成率，补全真实指标 ← 体现迭代能力
