# 我的定期预测实验室 (`my-forecasts/`)

这是 Forecast Lab 公开版自带的**个人预测账本示范模板**（内置 1 条示范预测卡 `2026-us-datacenter-power`）。

你可以 Fork 本仓库后，直接用 `toolkit/periodic_tracker.py` 或 AI Agent 在这里登记、冻结并定期复盘你自己的前瞻预测：

```bash
# 添加新预测卡
python3 toolkit/periodic_tracker.py --case my-forecasts add \
  --id "2026-my-first-forecast" \
  --domain "科技、商业与产业颠覆" \
  --statement "在此写下你的可证伪预测..." \
  --horizon "2026-2029" \
  --scope "权威数据源与统计口径" \
  --method "主透镜" \
  --counter-lens "反校验透镜" \
  --indicators "领先指标" \
  --falsification "证伪条件"

# 校验账本完整性并生成报告
python3 toolkit/pipeline.py --case my-forecasts check
python3 toolkit/pipeline.py --case my-forecasts report
```

完整操作指南见 [`docs/04-fork-and-agent-workflow.md`](../docs/04-fork-and-agent-workflow.md)。
