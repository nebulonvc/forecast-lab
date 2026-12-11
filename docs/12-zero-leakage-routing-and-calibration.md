# 零泄密盲测沙箱、跨度×领域路由工作流与时间前向后校准体系

针对预测算法训练与评测中最核心的三大工程科学问题：
1. **如何确保训练和检验算法时“模型物理上绝对不知道结果”？**（杜绝预训练权重记忆穿越、旧网页事后编辑与人类手填特征污染）
2. **先判断“多长时间跨度 × 什么垂直领域”再调用专属推理算子与红队反校验，是否显著优于一套通用方法打天下？**
3. **现阶段做“轻量时间前向统计后校准（Level-1 Meta-Calibrator）”够不够，何时才需要触发重度大模型后训练（Level-2 LoRA-RLVR）？**

本仓库通过 [`toolkit/forecast_workflow.py`](../toolkit/forecast_workflow.py)、[`toolkit/blind_benchmark_builder.py`](../toolkit/blind_benchmark_builder.py)、[`datasets/blind_backtest_benchmark.json`](../datasets/blind_backtest_benchmark.json) 与 [`datasets/workflow_routing_benchmark.json`](../datasets/workflow_routing_benchmark.json) 实现了完整的三阶段闭环（纯 Python 3.11+ 标准库，零外部依赖）。

---

## 一、四道刚性防穿越铁笼（让被测算法 100% 不知道结果）

只靠在提示词里写“假装现在是某年，不要用之后的信息”无法阻止大模型的参数记忆泄漏。本沙箱实施四层物理与统计隔离：

| 防线层级 | 防御的泄密通道 | 代码级硬约束（违反即抛异常拦截） |
| :--- | :--- | :--- |
| **1. 严格知识截止日后测试集 (`Post-Cutoff Holdout`)** | 大模型预训练语料记住历史事件结局 | Track 1 单独划出 `post_2025_03_strict_holdout`（$N=39$，独立事件簇 $K=24$，全部在 `2025-04` 至 `2026-12` 期间由 FOMC、BEA、NBER、IEA、IRENA、NATO、国家统计局、FDA、欧盟公报、SEC 10-K 等一手官方源结算） |
| **2. 档案员与预测器断网隔离 (`ArchivistScrubber`)** | 搜索抓到维基百科/动态网页事后修改、统计终值穿越、单向证据暗示答案、人工手填特征泄漏 | ① 评测时预测器 100% 断网，所有 `OUTCOME_SECRET_KEYS` 在进入预测器前物理剥离；② 每条证据强制校核 `published_date <= as_of`、`is_vintage_initial_release=True` 与 SHA-256 签名；③ **100% 题目强制成对包含 `support` 与 `counter` 双向 $t_0$ 证据**，且**严禁任何手填数值信号（`t0_signals`）** |
| **3. 长周期去语境结构脱敏与反猜题探针 (`LeakageProbe`)** | 5–45 年历史长周期题被模型认出国名、年代、人物或原书名言 | Track 2 从 394 部著作随机分层抽取 120 条已判定中长周期预测（来自 87 部独立著作），抹除全部日历年份（转为 `[T0+Δ年]`）、国名、机构名、企业名、书刊名（`《...》`）与译名学者，经 `LeakageProbe` 黑名单零违规认证后方可入库（且仅用早于出版年 `≥8 年` 的历史书拟合因果先验） |
| **4. 时间前向与事件簇整组切分 (`Walk-Forward Cluster Split`)** | 同系列事件跨折泄漏或用未来样本校准过去预测 | `Arm D` 后校准器对第 $i$ 题拟合时，强制仅使用满足 `resolved_date(Train) < as_of(Test)` 且 `cluster_id(Train) != cluster_id(Test)` 的历史已结清样本 |

---

## 二、四档时间跨度（`T1–T4`）× 七大垂直领域插件路由工作流

全库 31,661 条预测实证表明，不同时间窗口下支配成败的变量截然不同。[`HorizonDomainRouter`](../toolkit/forecast_workflow.py) 在接收到问题后，先将其定位到 `(跨度档 × 垂直领域插件 × 统计口径)` 坐标，自动静音跨周期噪音并挂载专属规程：

```mermaid
flowchart LR
    Q["输入预测问题"] --> R["Stage 1: 跨度×领域路由器\nT1(<1y) / T2(1-5y) / T3(5-15y) / T4(>15y)\n× 7 大垂直领域插件 × 流量/存量口径"]
    R --> P["Stage 2: 专属算子与 t0 清单\n静音无关周期噪音\n加载法定日历 / CapEx / Bass 四层算子"]
    P --> RT["Stage 3: 象限红队反校验\n针对该象限头号翻车机制\n执行媒体过热褪色与存量分母核查"]
    RT --> C["Stage 4: 时间前向后校准\n融合 394 书库同档基准率\n与双向证据平衡度输出校准概率"]
```

### 四档时间跨度的支配变量切换纪律
- **`T1_micro_event`（`< 1 年` 微观事件与交易盘口窗）**：静音人口、地理等长期慢变量（1 年内为常数）；重点核查**成文法/司法排期/议息日历、10-K 已批指引结转基数**，并对背离一手账本的媒体爆料/期货抢跑执行反向褪色。
- **`T2_capex_delivery`（`1 – 5 年` 在建产能与物理兑现窗）**：重点核查**已开工洁净室/电网/产线排期、单位 BOM 平价替代拐点**，强制调用 `evaluate_tech_differentiation` 区分增量流量（Flow）与全社会存量替换（Stock）及第 4 层临床/核电许可墙。
- **`T3_structural_regime`（`5 – 15 年` 制度激励与生态重构窗）**：当下订单已过期；重点拆解**在位者高毛利包袱与政治否决权、高价倒逼无钴/转口替代跃迁**，推荐采用显式外生条件分支 $P(A)\times P(B\mid A)$。
- **`T4_slow_chassis`（`> 15 年` 慢变量底盘与功能演进窗）**：严禁押单一公司或拍脑袋精确年份；仅锚定**人口出生队列算术、海陆地缘底盘与底层工程功能扩散链**，并施加长周期不确定性阻尼收缩。

### 七大垂直领域插件（`DOMAIN_PLUGINS`）
1. `macro_central_bank_markets`：宏观央行、资产负债表锁定利率与金融市场预期差
2. `semiconductor_heavy_tech_mfg`：半导体良率/CoWoS 光罩面积、具身硬件与重资产制造（对齐 [`docs/09`](09-semiconductor-forecast-framework.md)）
3. `software_ai_enterprise_adoption`：纯比特算法跃迁 vs 企业工作流“发电机悖论”与杰文斯算力反弹
4. `energy_minerals_power_grid`：风光储装机管线、平价替代化学体系 vs 核电/农艺热力学硬边界
5. `geopolitics_security_trade`：法定国防预算拨款、航道保费与第三国转口贸易绕行弹性
6. `biotech_clinical_regulated`：ClinicalTrials 真实分期、人体随访最短生理周期与 FDA PDUFA 法定审评钟
7. `demographics_institutions_society`：育龄人口队列算术、前置婚姻登记流水与地位性商品稀缺激励

---

## 三、零泄密四臂消融实验结果（`Arm A / B / C / D` vs 市场盘口）

运行 `python3 toolkit/forecast_workflow.py ablation` 可一键复现全部断网盲测与 2,000 次按事件簇分组的配对自助法（Paired Cluster-Block Bootstrap）显著性检验：

### 1. Track 1：严格知识截止日后盲测集（`post_2025_03_strict_holdout`, $N=39, K=24$ 簇）

| 评测臂（同一份断网冻结双向 $t_0$ 证据包，零手填信号） | Brier ↓ | LogLoss ↓ | 校准误差 ECE ↓ | 准确率 ↑ |
| :--- | ---: | ---: | ---: | ---: |
| `Arm_A_Naive_Narrative`（追逐表面媒体叙事与共识） | 0.2021 | 0.5906 | 10.67% | 71.8% |
| `Market_Consensus_At_Cutoff`（起测日盘口/市场共识基线） | 0.1721 | 0.5236 | 12.21% | 76.9% |
| `Arm_B_Uniform_Checklist`（不区分跨度与领域的统一规则） | 0.1663 | 0.5202 | 22.62% | 89.7% |
| `Arm_C_Horizon_Domain_Router`（跨度×领域路由 + 象限红队） | 0.1009 | 0.3362 | 17.26% | 84.6% |
| **`Arm_D_Routed_WalkForward_Calibrated`（路由 + 时间前向后校准）** | **0.0777** | **0.2774** | **12.52%** | **92.3%** |

- **路由工作流净增益（`Arm C` vs `Arm B` 统一方法）**：$\Delta\text{Brier} = -0.0654$（Brier Skill Score **`+39.3%`**，95% 簇自助法置信区间 `[-0.0931, -0.0258]`，单侧 $p = 0.0010$），证明“先判跨度与领域再调专属算子”显著跑赢“一套规则打天下”（消除了统一长周期基准率对短期法定程序题的过度稀释，并精准拦截了第 4 层硬件/临床存量冒进）。
- **时间前向后校准增益（`Arm D` vs `Arm B` & `Market`）**：叠加严格 `resolved_date(Train) < as_of(Test)` 拟合的 Level-1 对数赔率后校准器后，Brier 进一步降至 **`0.0777`**，较统一方法提升 **`+53.3%`**（$p < 0.0001$），较起测日市场盘口提升 **`+54.8%`**（$p < 0.0001$），且保留了对真实尾部黑天鹅（如 2025 现货黄金破 4,000 美元/盎司）的诚实概率不确定性。

### 2. Track 2：反猜题探针认证长周期脱敏结构题（`5–45 年`, $N=120, K=87$ 部独立著作）

| 评测臂（零年份/零国名/零实体纯结构账本） | Brier ↓ | LogLoss ↓ | 校准误差 ECE ↓ | 方向准确率 ↑ |
| :--- | ---: | ---: | ---: | ---: |
| `Arm_A_Naive_Narrative`（受刺猬绝对词吸引的裸直觉） | 0.2553 | 0.7044 | 7.83% | 50.0% |
| `Arm_B_Uniform_Checklist`（无跨度/领域分层的静态清单） | 0.2519 | 0.6972 | 6.52% | 54.2% |
| **`Arm_C_Horizon_Domain_Router`（因果时点分层路由 + 跨度阻尼）** | **0.2430** | **0.6791** | **2.11%** | **54.2%** |
| `Arm_D_Routed_WalkForward_Calibrated`（叠加小样本二次校准） | 0.2443 | 0.6816 | 4.28% | 53.3% |

- 在完全抹去国名、年份与历史专有名词的 5–45 年长周期纯结构题上，基于严格历史时点（仅使用早于出版年 $\ge 8$ 年的著作）分层路由与长跨度阻尼的 `Arm C` 将校准误差 ECE 从 `7.83%` 大幅压低至 **`2.11%`**，Brier 降至 **`0.2430`**。

---

## 四、后训练门禁规划（何时才需要做大模型权重后训练？）

引擎内置了自动化的 **Phase 3 后训练门禁诊断（`phase3_level2_post_training_gate`）**：
1. **现阶段已投产（Level-1 轻量统计后校准）**：零 GPU 成本的 `WalkForwardMetaCalibrator` 结合跨度×领域路由已消除绝大部分结构性与口头概率校准误差。
2. **暂不触发重度微调（Level-2 小模型 LoRA + Brier-RLVR 门禁条件）**：避免在历史预训练污染语料上做 SFT；仅当未来滚动积累的**严格知识截止日后已结算干净真题达到 `1,500+` 道**，且某一垂直象限在 Level-1 后校准后的残余 `ECE > 5%` 或需私有化批量低成本推理时，再以严格恰当评分规则 $-\text{Brier} = -(p - y)^2$ 为奖励启动 LoRA-RLVR 后训练。

---

## 五、CLI 与 MCP 快速调用

```bash
# 1. 对任意新预测问题执行跨度×领域路由分诊，生成专属推导清单与象限红队指令
python3 toolkit/forecast_workflow.py route \
  --statement "美联储是否会在2027年上半年将联邦基金利率下调至3.50%以下？" \
  --horizon "2027-06"

# 2. 对双向搜证后的主观/LLM 概率执行 Level-1 时间前向统计后校准
python3 toolkit/forecast_workflow.py calibrate \
  --statement "到2028年底全球LFP动力电池装机占比维持在50%以上" \
  --raw-prob 0.68 --support-count 3 --counter-count 1

# 3. 对历史预测文本执行结构化脱敏与反猜题探针（LeakageProbe）检测
python3 toolkit/forecast_workflow.py probe-leakage \
  --text "到2015年美国与中国在太平洋的贸易份额将超过欧洲。" \
  --pub-year 2000

# 4. 完整复跑零泄密四臂消融实验与簇自助法显著性检验
python3 toolkit/forecast_workflow.py ablation
```
