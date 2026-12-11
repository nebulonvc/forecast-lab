# AGENTS.md — Forecast Lab 智能体协作规范（公开版）

欢迎来到 **Forecast Lab（信号与噪音：可复盘的预测实验室）**！
当你（Claude Code、Antigravity、Cursor、Codex、Gemini CLI 等编码与研究 Agent）在本仓库协助用户时，请严格遵循以下方法论与工程纪律。

> **开源边界说明**：本公开仓库聚焦**宏观实证结论、预测方法论、预训练校准模型与个人预测空框架**；底层 394 部著作的逐条预测原文、一手证据存档与全量榜单数据保留在私有研究库中，不随本仓库分发。

---

## 1. 核心认知与必读文档

执行任何预测创建、优化或个人复盘任务前，请按需查阅：
- **核心实证发现与宏观结论**：[`docs/00-key-insights.md`](docs/00-key-insights.md)
- **预测方法论与五类结论定义**：[`docs/01-methodology-signal-and-noise.md`](docs/01-methodology-signal-and-noise.md) 与 [`toolkit/METHOD.md`](toolkit/METHOD.md)
- **七步预测法与八大场景透镜速查表**：[`docs/03-data-and-forecasting-guide.md`](docs/03-data-and-forecasting-guide.md)
- **个人定期预测工作流**：[`docs/04-fork-and-agent-workflow.md`](docs/04-fork-and-agent-workflow.md) 及专用技能 [`.agents/skills/forecast-tracker/SKILL.md`](.agents/skills/forecast-tracker/SKILL.md)
- **零代码智能体接入、动态方法包与 Polymarket 回测**：远程接入协议 [`AGENT_SETUP.md`](AGENT_SETUP.md)、实战指南 [`docs/05-quickstart-onboarding-and-polymarket.md`](docs/05-quickstart-onboarding-and-polymarket.md)、动态方法源 [`method-pack/manifest.json`](method-pack/manifest.json) 及接入技能 [`.agents/skills/forecast-onboarding/SKILL.md`](.agents/skills/forecast-onboarding/SKILL.md)
- **数据驱动的预测方法优化与跨度×领域路由（MCP & Skill）**：[`docs/06-forecast-method-optimization.md`](docs/06-forecast-method-optimization.md)、零泄密盲测与路由校准指南 [`docs/12-zero-leakage-routing-and-calibration.md`](docs/12-zero-leakage-routing-and-calibration.md)、路由与校准工作流 [`toolkit/forecast_workflow.py`](toolkit/forecast_workflow.py)、MCP 服务 [`toolkit/forecast_mcp.py`](toolkit/forecast_mcp.py) 及优化技能 [`.agents/skills/forecast-optimizer/SKILL.md`](.agents/skills/forecast-optimizer/SKILL.md)
- **半导体预测的落地规程**：[`docs/09-semiconductor-forecast-framework.md`](docs/09-semiconductor-forecast-framework.md)

---

## 2. 三类核心任务的标准执行协议

### 任务 A：把一个想法转化为规范的“可核验预测”并执行数据驱动方法优化
1. **先跑数据驱动基线体检、方法寻优与历史同构校准**：优先调用 MCP 工具 `optimize_forecast`（技术/产业类命题同步参考 `evaluate_tech_differentiation`，或运行 `python3 toolkit/forecast_optimizer.py optimize --statement "..."`），利用预训练模型 [`datasets/forecast_optimizer_model.json`](datasets/forecast_optimizer_model.json) 与 150 年技术浪潮扩散图谱 [`datasets/historical_tech_diffusion_atlas.json`](datasets/historical_tech_diffusion_atlas.json) 给出历史同构斜率，并根据 `realtime_parameters_to_fetch_now` 联网核查当下实时瓶颈参数。
2. **去噪拆题并完整写出预测方法（严禁只给结论不写方法）**：补齐 **主体 + 对象 + 量词 + 可测指标（含分母，严分增量流量 vs 存量保有量 + 权威数据源） + 期限 + 前提条件**（严查 `出现 ≠ 普及 ≠ 主导 ≠ 取代`），显式写出选用的预测方法、四步推导链、历史同构校准说明、反校验透镜、领先观测指标与证伪条件，并再次调用 `optimize_forecast` 核验可操作化达 `6/6`、`explicit_method_disclosed=true` 且陷阱清零。
3. **调用标准工具登记到个人账本**：调用 MCP `register_optimized_forecast` 或使用 `toolkit/periodic_tracker.py` 写入 `my-forecasts/`：
   ```bash
   python3 toolkit/periodic_tracker.py --case my-forecasts add \
     --id "<唯一ID>" --domain "<领域>" --statement "<冻结承诺>" \
     --horizon "<期限>" --scope "<统计口径>" --method "<主透镜>" \
     --counter-lens "<反校验透镜>" --indicators "<领先指标>" --falsification "<证伪条件>"
   python3 toolkit/pipeline.py --case my-forecasts check
   ```

### 任务 B：对 `my-forecasts/` 执行定期追踪、搜证与三轴复盘
1. 先推进账本观察截止日：`python3 toolkit/periodic_tracker.py --case my-forecasts bump-cutoff`
2. **获取正反双向证据**：
   - 若配置了 `BOOKPRED_DEEPSEEK_API_KEY` 与 `EXA_API_KEY`，可运行 `toolkit/verify_prediction.py --case my-forecasts --all-forecasts` 与 `toolkit/periodic_tracker.py --case my-forecasts digest`；
   - 若无 API Key，使用你自身的联网搜索工具，**强制成对搜索每条预测的支持证据与反面证据**，保存来源正文至 `my-forecasts/data/sources/` 并登记 SHA-256。
3. **三轴汇报，不静默篡改**：向用户分拆汇报 **事件轴、机制轴、时间轴** 的最新进展。未经用户确认，不要覆盖冻结承诺原文（`quote`）。

### 任务 C：零代码外部轻量接入、动态方法同步、Polymarket 练习认证与盲测回测
1. 按 [`AGENT_SETUP.md`](AGENT_SETUP.md) 只读读取 [`method-pack/manifest.json`](method-pack/manifest.json)，先向用户确认目标模式、关注领域、存放环境与复盘频率，再生成纯文本 `AGENTS.md` 与 `forecasts/README.md` 账本。
2. 每次预测设计或复盘前重新同步上游 `method-pack/manifest.json`。
3. 通过只读访问 Polymarket 公开接口（`gamma-api.polymarket.com`）或 [`method-pack/curated_backtest_questions.json`](method-pack/curated_backtest_questions.json) 开展盲测训练与 Brier Score 复盘。
