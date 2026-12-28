# 🏭 制造业生产监控智能体（v3）

> 面向车间负责人的端到端生产监控 Web 应用：数据上传 → 多维分析 → AI 日报生成 → 在线编辑 → 一键导出。

## 一、业务痛点
- 生产数据散在 MES/ERP，负责人手动导 Excel、手写日报，慢且易错。
- 刀具磨损、过载等异常靠人盯，发现即停机损失。

## 二、核心功能（对应 src/app.py 四个标签页）
1. **明细数据**：按产品线/故障类型/Product ID 实时筛选，一键导出筛选结果 CSV。
2. **多维度分析中心**：
   - 故障根因散点图①「刀具磨损 vs 过程温度」：验证 200min 磨损预警线有效性。
   - 故障根因散点图②「扭矩 vs 转速」：识别 Power Failure 的 L 型分布（飞车/堵转）。
   - 关键指标统计表 + 自定义维度对比散点图。
3. **AI 日报生成**：调用智谱 GLM-4-flash，基于**代码计算的真实指标**生成「概况/预警/分析/建议」四模块日报。
4. **在线编辑与导出**：Markdown 语法速查 + 在线修改 + 导出排版完整的 HTML / 纯文本 TXT。

## 三、数据接入清单
数据源：Kaggle 公开真实工业数据 AI4I 2020（10000 条，见 `data/predictive_maintenance.csv`）。

| 原始字段 | 业务映射 |
|---|---|
| Target (0/1) | 良品达成率 / 故障率 |
| Tool wear [min] | 刀具寿命 → 耗材/缺料预警（200min 线） |
| Failure Type | 故障根因分布 |
| Torque / Rotational speed | 动力负载异常分析 |

## 四、技术栈与架构
Python · Pandas（清洗+指标计算）· 智谱 GLM-4-flash（生成）· Streamlit（Web）· Plotly（可视化）
[真实数据] → [Pandas 清洗/指标计算] → [异常过滤] → [GLM 生成日报] → [在线编辑/导出 HTML]

## 五、评测与上线复盘
- **指标校验**：良品达成率 = (总批次−故障批次)/总批次，由代码计算，杜绝模型幻觉。
- **根因验证**：散点图确认 Overstrain/Tool Wear 故障集中于磨损>200min 区，验证预警线。
- **迭代**：v1 跑通全链路但总产量为占位符 → v2 用代码反推真实达成率补全 → v3 Web 化 + 可视化 + 可导出。
- **工程权衡**：评估 weasyprint 服务端生成 PDF 后主动放弃（Windows 依赖链过重），改用零依赖的 HTML 导出 + 浏览器打印，体现"最小依赖解决真实问题"。
- **密钥隔离**：API Key 独立于 `my_key.py`，经 `.gitignore` 屏蔽，不入库。

## 六、如何运行
```bash
pip install streamlit pandas plotly zhipuai
# 根目录创建 my_key.py，写入 API_KEY = "你的智谱密钥"
streamlit run src/app.py

