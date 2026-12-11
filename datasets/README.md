# Public Model & Method Artifacts (`datasets/`)

本公开仓库聚焦 **宏观研究结论、预测方法论、开箱即用的概率校准模型与个人预测框架**。

为了保护底层研究语料的版权与长期研究价值，**394 部著作的 31,661 条逐条预测、原始证据存档、长周期盲测脱敏题面、全量书级/作者级排行榜 CSV 与 330 条精选明细数据均保留在私有研究库中，不随本公开仓库分发**。

本目录仅公开发布 **4 个不含任何原始逐条文本或单书明细的聚合参数/图谱文件**，供 `toolkit/forecast_optimizer.py`、`toolkit/forecast_workflow.py` 与 `toolkit/forecast_mcp.py` 零依赖直接加载：

| 文件 | 大小 | 说明 |
| :--- | :--- | :--- |
| `forecast_optimizer_model.json` | ~529 KB | 基于全库 394 部著作 / 31,661 条历史预测训练的 `SuperLearner` 校准模型权重、先验分布与树模型参数（不含原始语料文本） |
| `historical_tech_diffusion_atlas.json` | ~16 KB | 基于公开学术文献（Comin-Hobijn NBER CHAT / Bass S-Curve）整理的 1882–2025 年 12 次技术浪潮四层扩散基线参数 |
| `optimization_benchmark.json` | ~8 KB | 校准模型在留出交叉验证集上的 Brier Score、ECE 与特征增益汇总指标 |
| `workflow_routing_benchmark.json` | ~11 KB | 跨度×领域路由器（`T1–T4` × 7 大领域）与 Level-1 时间前向后校准器拟合权重及零泄密四臂消融实验聚合指标（不含任何原始题面文本） |

> 完整宏观结论与核心统计图表请阅读仓库根目录 [`README.md`](../README.md) 与 [`docs/00-key-insights.md`](../docs/00-key-insights.md)。
