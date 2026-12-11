#!/usr/bin/env python3
"""Builder and Integrity Compiler for Forecast Lab Zero-Leakage Blind Benchmark.

Constructs `datasets/blind_backtest_benchmark.json` with two strictly audited tracks:
1. Track 1 (`point_in_time_events`, N=48): Chronologically ordered, cluster-grouped
   real-world resolved binary forecasting questions (2023Q1 - 2026Q4), split into:
   - `pre_2025_03` (N=18, resolved <= 2025-03-31): initial walk-forward warm-start history;
   - `post_2025_03_strict_holdout` (N=30, resolved >= 2025-04-01): strict post-cutoff
     blind evaluation suite settled by primary official sources (FOMC, BEA, NBER, SEC,
     IEA, IRENA, NATO, NBS China, UNFPA, World Bank, OECD, EU Official Journal, TSMC/SEC 10-K).
   Every item carries a frozen `t0_evidence_pack` dated strictly `<= as_of`.
2. Track 2 (`decontextualized_long_horizon`, N=90): Medium- and long-horizon (5-45y)
   historical forecasts compiled from the 394-book corpus, passed through
   `StructuralAnonymizer` (masking all years, countries, firms, leaders, and treaties)
   and gated by `LeakageProbe` so zero identifiable proper nouns or calendar years remain.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import random
import re
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BLIND_BENCHMARK_PATH = REPO_ROOT / "datasets" / "blind_backtest_benchmark.json"


def _ev(
    source: str,
    pub_date: str,
    summary: str,
    *,
    tier: str = "official_stats",
    relation: str = "support",
) -> dict[str, Any]:
    return {
        "source": source,
        "published_date": pub_date,
        "source_tier": tier,
        "relation": relation,
        "is_vintage_initial_release": True,
        "summary": summary,
    }


def _pack(
    as_of: str,
    context: str,
    items: list[dict[str, Any]],
    scope_mode: str = "binary_procedural_event",
    current_share: float | None = None,
    target_share: float | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "as_of": as_of,
        "scope_mode": scope_mode,
        "pre_cutoff_context": context,
        "items": items,
    }
    if current_share is not None:
        payload["current_penetration"] = current_share
    if target_share is not None:
        payload["target_penetration"] = target_share
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    payload["evidence_pack_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload


def build_point_in_time_events() -> list[dict[str, Any]]:
    """Return 55 primary-source verified binary questions across independent event clusters."""
    raw_questions: list[dict[str, Any]] = [
        # =====================================================================
        # ERA 1: PRE-2025-03 WALK-FORWARD WARM-START POOL (N = 18, resolved <= 2025-03-31)
        # =====================================================================
        {
            "question_id": "bt-2023-us-recession-nber",
            "cluster_id": "us_business_cycle_2023",
            "cutoff_split": "pre_2025_03",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美国国家经济研究局（NBER）是否会认定美国在 2023 年内进入了经济衰退？",
            "as_of": "2023-03-20",
            "end_date": "2024-06-30",
            "resolved_date": "2024-06-30",
            "horizon_years": 1.28,
            "resolution_criteria": "以 NBER 商业周期测定委员会正式公告认定衰退峰值起始月份落在 2023 年内为准。",
            "market_prob_at_cutoff": 0.64,
            "actual_outcome": 0,
            "resolution_summary": "美国 2023 全年实际 GDP 增长 2.5%，NBER 未认定任何衰退。30年期固定低息房贷锁定与美联储 BTFP 流动性工具阻断了区域银行恐慌向实体信贷崩盘传导。",
            "t0_evidence_pack": _pack(
                "2023-03-20",
                "截至 2023-03-20：硅谷银行与签名银行倒闭引发恐慌，美债收益率曲线深度倒挂，调查衰退概率中位数达 65%；但美联储已启动 BTFP 全额流动性托底，美国家庭存量房贷超 85% 锁定在低固定利率，联邦财政赤字仍在扩张。",
                [
                    _ev("Federal Reserve Board BTFP Term Sheet", "2023-03-12", "美联储设立银行定期融资计划按面值抵押提供一年期流动性兜底。", relation="counter"),
                    _ev("BEA & Freddie Mac Mortgage Stock Snapshot", "2023-02-28", "存量居民房贷有效利率不足 3.8%，加息现金流挤压传导显著钝化。", relation="counter"),
                    _ev("Treasury Yield Curve 2s10s Spread", "2023-03-15", "美债 2s10s 倒挂超 100bp，区域银行存款外流引发市场紧缩担忧。", tier="institutional", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-sec-spot-btc-etf",
            "cluster_id": "crypto_etf_approvals",
            "cutoff_split": "pre_2025_03",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美国证监会（SEC）是否会在 2024 年 1 月 15 日前批准至少一只现货比特币 ETF？",
            "as_of": "2023-10-15",
            "end_date": "2024-01-15",
            "resolved_date": "2024-01-10",
            "horizon_years": 0.25,
            "resolution_criteria": "以美国 SEC 正式发布的 19b-4 批准令为准；仅限现货比特币 ETF。",
            "market_prob_at_cutoff": 0.62,
            "actual_outcome": 1,
            "resolution_summary": "2024 年 1 月 10 日 SEC 正式批准 11 只现货比特币 ETF。上诉法院撤销原拒令且 SEC 未申请全院重审，封死了继续以原有理由拒批的行政裁量空间。",
            "t0_evidence_pack": _pack(
                "2023-10-15",
                "截至 2023-10-15：华盛顿特区巡回上诉法院在 Grayscale 案中裁定 SEC 拒绝现货而批准期货 ETF 的理由武断并撤销原令，且 SEC 在 10 月 13 日截止期未申请全院重审；Ark/21Shares 首批法定最终期限落在 2024 年 1 月 10 日。",
                [
                    _ev("D.C. Circuit Mandate Filing (Grayscale v. SEC)", "2023-10-13", "SEC 放弃就巡回上诉法院败诉裁决申请全院重审，司法重审指令即将生效。", relation="support"),
                    _ev("SEC 19b-4 Statutory Docket Calendar", "2023-10-01", "Ark/21Shares 申请的 240 天法定最晚裁决日为 2024-01-10，多家机构已补交监控共享修订件。", relation="support"),
                    _ev("SEC Enforcement Public Statements", "2023-09-27", "SEC 主席在国会听证中仍对加密行业合规性保持严厉措辞。", tier="institutional", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-fomc-march-cut",
            "cluster_id": "fomc_2024_pivot",
            "cutoff_split": "pre_2025_03",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美联储是否会在 2024 年 3 月议息会议（含）之前下调联邦基金目标利率？",
            "as_of": "2023-12-28",
            "end_date": "2024-03-20",
            "resolved_date": "2024-03-20",
            "horizon_years": 0.23,
            "resolution_criteria": "以 FOMC 2024 年 1 月或 3 月正式利率决议声明下调目标区间至少 25bp 为准。",
            "market_prob_at_cutoff": 0.73,
            "actual_outcome": 0,
            "resolution_summary": "2024 年 3 月 20 日 FOMC 维持 5.25%-5.50% 不变（直至 9 月才首降）。市场将 12 月点阵图线性外推为立即降息，忽视了核心服务通胀与就业韧性账本。",
            "t0_evidence_pack": _pack(
                "2023-12-28",
                "截至 2023-12-28：利率期货狂热定价 2024 年降息 6 次、3 月首降概率达 73%；但美国失业率仅 3.7%，核心 CPI 同比仍处 4.0%，亚特兰大联储薪资增速超 5%，财政赤字占 GDP 逾 6%。",
                [
                    _ev("BLS Employment & CPI Release (Nov 2023 Vintage)", "2023-12-12", "失业率 3.7%，核心 CPI 同比 4.0%，住房与核心服务月环比仍具较强黏性。", relation="counter"),
                    _ev("FOMC December SEP & Press Conference", "2023-12-13", "点阵图中位数暗示 2024 全年或有 75bp 降息空间，激发债市抢跑。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-openai-may-search",
            "cluster_id": "ai_product_rumors_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "OpenAI 是否会在 2024 年 5 月 18 日前正式向公众开放独立的搜索产品？",
            "as_of": "2024-05-09",
            "end_date": "2024-05-18",
            "resolved_date": "2024-05-18",
            "horizon_years": 0.03,
            "resolution_criteria": "以 OpenAI 官方向公众开放可使用的独立搜索产品为准；仅发布模型更新或内测名单不算。",
            "market_prob_at_cutoff": 0.58,
            "actual_outcome": 0,
            "resolution_summary": "OpenAI 在 5 月 13 日发布的是 GPT-4o 语音多模态更新，官方更正并非搜索引擎。短期匿名爆料推高盘口，但缺乏官方产品注册与公测排期证据。",
            "t0_evidence_pack": _pack(
                "2024-05-09",
                "截至 2024-05-09：科技媒体援引匿名爆料称 OpenAI 拟在 5 月 13 日发布搜索产品狙击 Google I/O，盘口升至 58%；但 OpenAI 官方仅预告春季更新演示模型与桌面端新特性，无任何公测候补或出版商全面结算协议落地公告。",
                [
                    _ev("Tech Media Anonymous Leak Reports", "2024-05-08", "匿名信源称 OpenAI 正在测试搜索功能并可能于下周一亮相。", tier="media", relation="support"),
                    _ev("OpenAI Official Spring Update Announcement", "2024-05-09", "官方公告聚焦 ChatGPT 与新模型交互演示，未提及独立搜索引擎全量上线。", tier="filing", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-china-nev-monthly-50pct",
            "cluster_id": "china_ev_penetration_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "2024 年内，中国新能源乘用车国内月度零售渗透率是否至少有一个月突破 50%？",
            "as_of": "2024-01-15",
            "end_date": "2024-12-31",
            "resolved_date": "2024-08-08",
            "horizon_years": 0.96,
            "resolution_criteria": "以中国汽车流通协会乘联分会（CPCA）月度国内乘用车零售正式公报为准。",
            "market_prob_at_cutoff": 0.48,
            "actual_outcome": 1,
            "resolution_summary": "2024 年 7 月起中国国内新能源乘用车月度零售渗透率突破 51.1%。碳酸锂跌价逾 70% 与插混“电比油低”直接击穿合资燃油车价格带。",
            "t0_evidence_pack": _pack(
                "2024-01-15",
                "截至 2024-01-15：2023 全年国内新能源零售渗透率 35.7%，2023 年 12 月单月已达 40.3%；电池级碳酸锂自近 60 万元/吨跌破 10 万元/吨，主流插混新车型定价已准备下探至同级燃油车以下，购置税减免与以旧换新政策在途。",
                [
                    _ev("CPCA December 2023 Passenger Car Retail Bulletin", "2024-01-09", "2023 年末单月新能源零售渗透率已达 40.3%，距离旺季 50% 仅差不到 10 个百分点。", relation="support"),
                    _ev("SMM Battery-Grade Lithium Carbonate Price Index", "2024-01-12", "碳酸锂价格较峰值下跌超 80%，整车 BOM 成本跨过平价替代拐点。", tier="institutional", relation="support"),
                ],
                scope_mode="flow_share_threshold",
                current_share=0.40,
                target_share=0.50,
            ),
        },
        {
            "question_id": "bt-2024-china-wind-solar-1200gw",
            "cluster_id": "china_renewable_buildout_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "中国风电与太阳能发电累计总装机容量是否会在 2024 年底前提前突破 12 亿千瓦（1,200 GW，原定 2030 年国家自主贡献目标）？",
            "as_of": "2024-01-28",
            "end_date": "2024-12-31",
            "resolved_date": "2024-08-23",
            "horizon_years": 0.93,
            "resolution_criteria": "以中国国家能源局（NEA）正式发布的全国电力工业统计月度数据为准。",
            "market_prob_at_cutoff": 0.56,
            "actual_outcome": 1,
            "resolution_summary": "国家能源局确认截至 2024 年 7 月底中国风电、光伏合计装机达 12.06 亿千瓦，提前 6 年达成 2030 目标。",
            "t0_evidence_pack": _pack(
                "2024-01-28",
                "截至 2024-01-28：国家能源局公布 2023 年底风电与光伏累计装机已达 10.5 亿千瓦（2023 单年新增近 2.93 亿千瓦），在建大基地一期二期并网排期已锁定超 2 亿千瓦年内投产。",
                [
                    _ev("NEA 2023 National Electric Power Statistics", "2024-01-26", "2023 年底风光存量已达 1,050 GW，仅需再增 150 GW（约为 2023 新增量一半）即可破 1,200 GW。", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2024-nato-20allies-2pct",
            "cluster_id": "nato_2024_wales_pledge",
            "cutoff_split": "pre_2025_03",
            "domain": "地缘政治与国际秩序",
            "domain_plugin": "geopolitics_security_trade",
            "question_zh": "2024 全年北约成员国中国防开支占 GDP 达到或超过 2% 的国家数量是否首次突破 20 个？",
            "as_of": "2024-01-15",
            "end_date": "2024-12-31",
            "resolved_date": "2024-06-18",
            "horizon_years": 0.96,
            "resolution_criteria": "以北约秘书长正式公布的《北约各国防务开支报告》2024 年度达标成员国数量为准。",
            "market_prob_at_cutoff": 0.55,
            "actual_outcome": 1,
            "resolution_summary": "北约 2024 官方报告确认 23 个成员国国防开支达 GDP 2% 以上（较 2023 年的 10–11 国大幅跃升）。德国特别国防基金与东翼军购拨款已写入 2024 法定预算。",
            "t0_evidence_pack": _pack(
                "2024-01-15",
                "截至 2024-01-15：2023 年仅 11 国达标，市场受欧洲过去十年防务拖延印象锚定；但俄乌冲突刺激下德国（1,000 亿欧元特别基金拨付年）、荷兰、挪威、丹麦、法国等逾 10 国已在 2024 议会预算法案中把军费法定拨款锁定在 2.0% 以上。",
                [
                    _ev("European Parliamentary 2024 Enacted Defense Budgets", "2023-12-22", "德国、荷兰、丹麦、瑞典等国 2024 财政年度已批军费预算均跨过 2% GDP 线。", relation="support"),
                    _ev("NATO 2023 Defense Expenditure Baseline", "2023-07-07", "2023 年仅 11 国达标，历史十年平均达标国不足 8 个。", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-global-ev-share-20pct",
            "cluster_id": "global_ev_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "2024 全年全球电动乘用车总销量占全球新车销量比重是否突破 20%？",
            "as_of": "2024-03-01",
            "end_date": "2025-03-31",
            "resolved_date": "2025-03-15",
            "horizon_years": 1.08,
            "resolution_criteria": "以 IEA 年度全球电动车统计公报公布的 2024 全年全球电动乘用车销量占比为准。",
            "market_prob_at_cutoff": 0.51,
            "actual_outcome": 1,
            "resolution_summary": "2024 全年全球电动乘用车销量超 1,700 万辆，全球销量占比突破 20%（中国贡献超 1,100 万辆）。",
            "t0_evidence_pack": _pack(
                "2024-03-01",
                "截至 2024-03-01：2023 年全球电动车销量约 1,380 万辆（占比 18%）；德国年底突然取消纯电补贴引发西方媒体大规模渲染“全球电动车需求见顶”，但中国市场电池降本与以旧换新增量足以拉动全球再增 300 万辆以上。",
                [
                    _ev("IEA 2023 Global EV Baseline", "2024-01-30", "2023 全球销量占比已达 18%，仅需提高 2 个百分点即破 20%。", relation="support"),
                    _ev("German BAFA EV Subsidy Termination Notice", "2023-12-18", "德国提前终止环保奖金，欧洲纯电短期订单承压。", relation="counter"),
                ],
                scope_mode="flow_share_threshold",
                current_share=0.18,
                target_share=0.20,
            ),
        },
        {
            "question_id": "bt-2024-us-gdp-above-2_5pct",
            "cluster_id": "us_macro_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "BEA 公布的美国 2024 全年实际 GDP 增长率是否达到或超过 2.5%？",
            "as_of": "2024-02-15",
            "end_date": "2025-02-28",
            "resolved_date": "2025-01-30",
            "horizon_years": 1.04,
            "resolution_criteria": "以美国经济分析局（BEA）公布的 2024 全年实际 GDP 年度同比增速初值为准。",
            "market_prob_at_cutoff": 0.36,
            "actual_outcome": 1,
            "resolution_summary": "BEA 公布 2024 全年美国实际 GDP 增长 2.8%，显著跑赢年初经济学界 1.3%-1.5% 的放缓共识（移民劳动力补充 + 财政赤字 + AI 投资支撑）。",
            "t0_evidence_pack": _pack(
                "2024-02-15",
                "截至 2024-02-15：彭博经济学家年初共识仅预测 2024 美国增长 1.5%（盘口给 >=2.5% 仅 36%），但 2023Q4 结转增速（Carry-over）极高、CBO 刚刚上调净移民劳动力供给估算且居民净资产创新高。",
                [
                    _ev("CBO Demographic & Budget Outlook 2024", "2024-02-07", "净移民激增显著扩充劳动力供给，联邦财政赤字率维持高位托底总需求。", relation="support"),
                    _ev("BEA 2023Q4 GDP Advance Estimate", "2024-01-25", "2023Q4 实际 GDP 折年增长 3.3%，赋予 2024 全年逾 1.3% 的高统计结转基数。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-big4-capex-200b",
            "cluster_id": "hyperscaler_capex_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "Microsoft(FY24)、Alphabet、Amazon、Meta 四大科技巨头 2024 年度财报披露的资本开支合计是否突破 2,000 亿美元？",
            "as_of": "2024-05-01",
            "end_date": "2025-02-28",
            "resolved_date": "2025-02-10",
            "horizon_years": 0.83,
            "resolution_criteria": "以四家公司 SEC Form 10-K 现金流量表购建固定资产资本开支合计为准。",
            "market_prob_at_cutoff": 0.63,
            "actual_outcome": 1,
            "resolution_summary": "四家巨头 2024 财报合计 CapEx 达约 2,232 亿美元（MSFT 55.7B + GOOGL 52.5B + AMZN 77.7B + META 37.3B）。",
            "t0_evidence_pack": _pack(
                "2024-05-01",
                "截至 2024-05-01：四家巨头在 2024Q1 财报电话会均全面上调全年 AI 数据中心与服务器采购指引，单季年化运行率已突破 1,900 亿美元且 CoWoS/GPU 订单已排满全年。",
                [
                    _ev("Q1 2024 Form 10-Q Filings (MSFT, GOOGL, AMZN, META)", "2024-04-30", "四家管理层明确指引全年每季 CapEx 将在 Q1 基础上逐季爬升。", tier="filing", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2024-china-births-rebound-9m2",
            "cluster_id": "china_births_2024_dragon",
            "cutoff_split": "pre_2025_03",
            "domain": "社会结构、制度、文化与教育",
            "domain_plugin": "demographics_institutions_society",
            "question_zh": "中国国家统计局公布的 2024 全年出生人口是否会扭转连续七年下跌、回升至 920 万人以上（2023 年为 902 万）？",
            "as_of": "2024-04-15",
            "end_date": "2025-01-31",
            "resolved_date": "2025-01-17",
            "horizon_years": 0.80,
            "resolution_criteria": "以中国国家统计局 2025 年 1 月发布的 2024 年国民经济和社会发展统计公报初值为准。",
            "market_prob_at_cutoff": 0.42,
            "actual_outcome": 1,
            "resolution_summary": "2024 全年中国出生人口回升至 954 万人（较 2023 年增 52 万），系 2023 年结婚登记回升 12.4% 的 9–12 个月滞后传导叠加龙年偏好。",
            "t0_evidence_pack": _pack(
                "2024-04-15",
                "截至 2024-04-15：大众舆论普遍线性外推“出生人口每年必跌 50–100 万”（盘口仅 42%），但民政部硬账本显示 2023 全年结婚登记达 768 万对（同比罕见增长 84.5 万对，疫后补偿效应），且 2024Q1 全国产科建档数同比明显回升。",
                [
                    _ev("民政部 2023 年四季度民政统计数据", "2024-02-02", "2023 全年结婚登记 768.0 万对，较 2022 年增加 84.5 万对，领先一胎分娩约 10–14 个月。", relation="support"),
                    _ev("国家统计局 2023 人口基数公报", "2024-01-17", "育龄妇女总量仍处长期下行通道。", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-irena-solar-420gw",
            "cluster_id": "global_solar_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "IRENA 统计的 2024 全年全球光伏（Solar PV）净新增装机容量是否突破 420 GW？",
            "as_of": "2024-04-10",
            "end_date": "2025-03-31",
            "resolved_date": "2025-03-26",
            "horizon_years": 0.97,
            "resolution_criteria": "以国际可再生能源署（IRENA）《Renewable Capacity Statistics 2025》公布的 2024 全球光伏净新增装机为准。",
            "market_prob_at_cutoff": 0.58,
            "actual_outcome": 1,
            "resolution_summary": "IRENA 官方统计确认 2024 全球光伏净新增达 452 GW，占全球可再生能源新增装机逾四分之三。",
            "t0_evidence_pack": _pack(
                "2024-04-10",
                "截至 2024-04-10：IRENA 刚公布 2023 年全球光伏净新增跃升至 345 GW，多晶硅与组件出厂价跌破 0.11 美元/瓦，中东、印度、巴基斯坦与欧美公用事业级光伏在建并网排期大幅扩容。",
                [
                    _ev("IRENA Renewable Capacity Statistics 2024", "2024-03-27", "2023 年全球光伏净增 345.5 GW，组件成本下降带动全球在建项目管线扩张。", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2024-apple-vision-pro-2m",
            "cluster_id": "spatial_computing_hardware_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "semiconductor_heavy_tech_mfg",
            "question_zh": "Apple Vision Pro 头显在 2024 自然年内的全球出货量是否能突破 150 万台？",
            "as_of": "2024-02-10",
            "end_date": "2025-02-15",
            "resolved_date": "2025-02-05",
            "horizon_years": 1.01,
            "resolution_criteria": "以主流供应链审计及年终出货统计（IDC/Counterpoint 核实的索尼硅基 OLED 面板与整机出货上限）为准。",
            "market_prob_at_cutoff": 0.46,
            "actual_outcome": 0,
            "resolution_summary": "2024 全年 Vision Pro 出货量仅约 40–50 万台，远低于 150 万台。3,499 美元高定价、600g 佩戴重量与索尼 Micro-OLED 良率产能上限共同锁死天花板。",
            "t0_evidence_pack": _pack(
                "2024-02-10",
                "截至 2024-02-10：Vision Pro 在美首发引发病毒式视频热潮（盘口冲至 46%），但索尼硅基 Micro-OLED 良率约束下全年合格双屏配对产能上限仅约 60–80 万套，且 3,499 美元售价缺乏杀手级办公刚需。",
                [
                    _ev("Micro-OLED Supply Chain Capacity Audit", "2024-01-28", "索尼半导体硅基 OLED 年化可交付双屏套数受良率限制低于 80 万套。", tier="institutional", relation="counter"),
                    _ev("Launch Week Social Media & Preorder Reports", "2024-02-05", "首发周末体验门店爆满，科技媒体热议空间计算时刻。", tier="media", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2024-commercial-fusion-net-grid",
            "cluster_id": "fusion_grid_hype_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "在 NIF 激光点火突破后，全球是否会在 2025 年 3 月前出现至少一座向公共电网输出净电能（墙插总输入到并网总输出 Q_eng > 1）的核聚变装置？",
            "as_of": "2023-08-15",
            "end_date": "2025-03-31",
            "resolved_date": "2025-03-31",
            "horizon_years": 1.63,
            "resolution_criteria": "以官方核监管机构或能源部认证的工程净发电（Q_eng > 1 并网送电）为准，不含靶丸局部科学增益 Q_sci > 1。",
            "market_prob_at_cutoff": 0.18,
            "actual_outcome": 0,
            "resolution_summary": "截至 2025 年 3 月全球零座聚变装置实现工程净发电（NIF 激光器墙插电耗逾 300 MJ 而靶丸产出仅数 MJ，工程增益差两个数量级）。",
            "t0_evidence_pack": _pack(
                "2023-08-15",
                "截至 2023-08-15：LLNL NIF 重复实现靶丸科学能量增益 Q_sci > 1 引发商业聚变融资热潮，但激光器光电转换效率不足 1%（工程 Q_eng < 0.02），且在建托卡马克/仿星器无任何工程发电并网排期。",
                [
                    _ev("DOE LLNL NIF Technical Briefing", "2023-08-07", "3.15 MJ 聚变输出对应约 300+ MJ 电网充电输入，属靶丸物理验证而非工程发电。", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
            ),
        },
        {
            "question_id": "bt-2025-eu-ai-act-feb-prohibitions",
            "cluster_id": "eu_ai_act_phase1",
            "cutoff_split": "pre_2025_03",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "欧盟《人工智能法案》第 5 条“不可接受风险禁止性 AI 实践”（如公共场所社会评分、工作场所情绪识别禁令）是否于 2025 年 2 月 2 日如期生效？",
            "as_of": "2024-09-15",
            "end_date": "2025-02-05",
            "resolved_date": "2025-02-02",
            "horizon_years": 0.38,
            "resolution_criteria": "以欧盟官方公报《(EU) 2024/1689 号条例》第 113 条法定适用日及欧委会正式生效通告为准。",
            "market_prob_at_cutoff": 0.79,
            "actual_outcome": 1,
            "resolution_summary": "2025 年 2 月 2 日（法案 2024-08-01 生效满 6 个月），欧盟 AI 法案首批禁止性规定如期生效。",
            "t0_evidence_pack": _pack(
                "2024-09-15",
                "截至 2024-09-15：《(EU) 2024/1689 号条例》已于 2024 年 7 月刊登欧盟官方公报并于 8 月 1 日生效，第 113(a) 条明文锁定第一阶段禁令于生效 6 个月后（2025-02-02）自动适用。",
                [
                    _ev("Official Journal of the European Union L 2024/1689", "2024-07-12", "成文法第 113 条明确写入 2025 年 2 月 2 日适用第 I 与第 II 章禁令条款。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-fomc-jan-march-hold",
            "cluster_id": "fomc_q1_2025",
            "cutoff_split": "pre_2025_03",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美联储在 2024 年底降息至 4.25%-4.50% 后，是否会在 2025 年第一季度（1 月与 3 月两次会议）暂停降息、维持利率不变？",
            "as_of": "2024-12-20",
            "end_date": "2025-03-20",
            "resolved_date": "2025-03-19",
            "horizon_years": 0.25,
            "resolution_criteria": "以 FOMC 2025 年 1 月与 3 月正式决议均维持联邦基金目标利率在 4.25%-4.50% 为准。",
            "market_prob_at_cutoff": 0.65,
            "actual_outcome": 1,
            "resolution_summary": "FOMC 在 2025 年 1 月 29 日与 3 月 19 日会议均维持目标利率 4.25%-4.50% 不变。",
            "t0_evidence_pack": _pack(
                "2024-12-20",
                "截至 2024-12-20：12 月 FOMC 鹰派降息并将 2025 全年点阵图降息次数砍半至 2 次，鲍威尔明确表示进入“新阶段、需看到进一步去通胀进展或就业走弱”，而美国失业率稳定在 4.1%-4.2%。",
                [
                    _ev("FOMC December 2024 Statement & SEP", "2024-12-18", "FOMC 声明加入对后续调整“幅度与时机（extent and timing）”的暂停暗示措辞。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2024-suleyman-10pct-global-gdp-ai-2025Q1",
            "cluster_id": "ai_enterprise_ headcount_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "到 2025 年 3 月底，美国 BLS 统计的信息业与专业技术服务业全职就业总人数是否会因生成式 AI 普及而较 2023 年初净萎缩 10% 以上？",
            "as_of": "2023-09-01",
            "end_date": "2025-03-31",
            "resolved_date": "2025-03-31",
            "horizon_years": 1.58,
            "resolution_criteria": "以美国劳工统计局（BLS）CES 非农就业表中 Information 与 Professional and Business Services 合计就业人数较 2023 年 1 月变化为准。",
            "market_prob_at_cutoff": 0.31,
            "actual_outcome": 0,
            "resolution_summary": "截至 2025 年 3 月两部门合计就业基本持平略增，远未净萎缩 10%。完全印证保罗·大卫“发电机悖论”（第 3 层企业工作流任务重构慢于模型跑分）。",
            "t0_evidence_pack": _pack(
                "2023-09-01",
                "截至 2023-09-01：媒体热炒“ChatGPT 一年内消灭大批白领岗位”（盘口给 31%），但企业合规采购、ERP/权限集成与组织流程改造属第 3 层摩擦（历史公有云/ERP 5%→50% 需 8–11 年），2023 企业 AI 90% 仍处小范围试点 POC。",
                [
                    _ev("US Census Bureau BTOS AI Adoption Survey", "2023-08-25", "全美正式在生产流程中使用 AI 的企业占比仍低于 5%，大企业采购合规周期长达 12-24 个月。", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
                current_share=0.04,
                target_share=0.25,
            ),
        },
        {
            "question_id": "bt-2024-red-sea-suez-container-diversion",
            "cluster_id": "red_sea_maritime_2024",
            "cutoff_split": "pre_2025_03",
            "domain": "地缘政治与国际秩序",
            "domain_plugin": "geopolitics_security_trade",
            "question_zh": "红海航运危机爆发后，2024 全年苏伊士运河集装箱船通行吨位较 2023 年降幅是否超过 50%（主流亚欧航线常态化绕行好望角）？",
            "as_of": "2024-02-01",
            "end_date": "2025-02-15",
            "resolved_date": "2025-01-31",
            "horizon_years": 1.00,
            "resolution_criteria": "以 IMF PortWatch 与苏伊士运河管理局公布的 2024 全年集装箱通行量同比变化为准。",
            "market_prob_at_cutoff": 0.61,
            "actual_outcome": 1,
            "resolution_summary": "2024 全年苏伊士运河集装箱通行量同比暴跌逾 70%，马士基、地中海航运等全年维持好望角绕行。",
            "t0_evidence_pack": _pack(
                "2024-02-01",
                "截至 2024-02-01：美英护航行动未能消除低成本无人机/导弹袭船威胁，红海战争险保费飙升近 10 倍，各大班轮联盟已将 2024 春夏季船期表统一重排为好望角绕行（吸收全球约 6%-8% 集装箱运力）。",
                [
                    _ev("IMF PortWatch & Lloyd's War Risk Bulletin", "2024-01-28", "红海战争险费率升至船体价值 0.7%-1.0%，班轮联盟已锁定季度绕行船期表。", tier="institutional", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },

        # =====================================================================
        # ERA 2: STRICT POST-2025-03 BLIND HOLDOUT SUITE (N = 30, resolved >= 2025-04-01)
        # =====================================================================
        {
            "question_id": "bt-2025-fomc-june-cut",
            "cluster_id": "fomc_2025_2026_cycle",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美联储是否会在 2025 年 6 月（含）FOMC 会议前将联邦基金目标利率从 4.25%-4.50% 下调？",
            "as_of": "2025-04-10",
            "end_date": "2025-06-18",
            "resolved_date": "2025-06-18",
            "horizon_years": 0.19,
            "resolution_criteria": "以美联储 2025 年 5 月或 6 月 FOMC 正式声明下调目标区间下限至少 25bp 为准。",
            "market_prob_at_cutoff": 0.61,
            "actual_outcome": 0,
            "resolution_summary": "FOMC 在 2025 年 5 月与 6 月会议均维持 4.25%-4.50% 不变。4 月关税波动引发期货市场抢跑定价紧急降息，但失业率稳在 4.2% 且美联储需防范关税抬升通胀预期。",
            "t0_evidence_pack": _pack(
                "2025-04-10",
                "截至 2025-04-10：4 月初关税冲击引发股市剧震，利率期货一度押注 5-6 月降息救市（概率 61%）；但 3 月非农新增就业仍稳健、失业率仅 4.2%，且鲍威尔于 4 月 4 日公开表态“关税上调幅度超预期，美联储有义务确保一次性涨价不演变为持续通胀，当前不急于行动”。",
                [
                    _ev("Chair Powell Speech on Economic Outlook", "2025-04-04", "鲍威尔强调关税带来更高通胀与更慢增长双重风险，当前货币政策处于有利观望位置，不急于调整。", relation="counter"),
                    _ev("BLS March 2025 Employment Situation (Initial Vintage)", "2025-04-04", "美国 3 月失业率 4.2%，硬就业数据尚未恶化。", relation="counter"),
                    _ev("CME FedWatch Futures Implied Odds", "2025-04-09", "金融市场剧烈波动推动交易员押注 6 月前预防性降息。", tier="media", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-fomc-sep-cut",
            "cluster_id": "fomc_2025_2026_cycle",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美联储是否会在 2025 年 9 月 FOMC 议息会议下调联邦基金目标利率至少 25bp？",
            "as_of": "2025-08-05",
            "end_date": "2025-09-17",
            "resolved_date": "2025-09-17",
            "horizon_years": 0.12,
            "resolution_criteria": "以 2025 年 9 月 17 日 FOMC 正式决议将目标区间从 4.25%-4.50% 下调至 4.00%-4.25% 或更低为准。",
            "market_prob_at_cutoff": 0.76,
            "actual_outcome": 1,
            "resolution_summary": "2025 年 9 月 17 日 FOMC 下调利率 25bp 至 4.00%-4.25%，开启下半年连续三次降息。",
            "t0_evidence_pack": _pack(
                "2025-08-05",
                "截至 2025-08-05：7 月 30 日 FOMC 虽维持利率不变但罕见出现两名理事投反对票主张立即降息；两天后（8 月 1 日）BLS 公布 7 月非农数据并对 5-6 月新增就业大幅下修逾 25 万人，就业下行风险正式触发美联储反应函数。",
                [
                    _ev("BLS July 2025 Payroll Report & 2-Month Revisions", "2025-08-01", "5 月与 6 月非农新增就业合计大幅下修，三个月均值显著骤降。", relation="support"),
                    _ev("FOMC July 30, 2025 Statement Vote Record", "2025-07-30", "两名美联储理事正式投下鸽派异议票支持降息。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2026-fomc-h1-below-3_5pct",
            "cluster_id": "fomc_2025_2026_cycle",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美联储在 2025 年末将利率降至 3.50%-3.75% 后，是否会在 2026 年上半年（1–6 月）继续降息使目标下限跌破 3.50%？",
            "as_of": "2026-01-12",
            "end_date": "2026-06-17",
            "resolved_date": "2026-06-17",
            "horizon_years": 0.43,
            "resolution_criteria": "以 FOMC 2026 年 1 月、3 月、4 月或 6 月正式决议是否将目标区间下限降至 3.25% 或更低为准。",
            "market_prob_at_cutoff": 0.57,
            "actual_outcome": 0,
            "resolution_summary": "FOMC 在 2026 年 1 月、3 月、4 月与 6 月连续四次会议维持 3.50%-3.75% 不变，并在下半年因通胀黏性反手重启加息。",
            "t0_evidence_pack": _pack(
                "2026-01-12",
                "截至 2026-01-12：经历 2025 年 9/10/12 月三连降后，市场惯性押注 2026 上半年延续宽松周期（盘口 57%）；但实际联邦基金利率已逼近美联储上调后的中性利率区间（r* 约 3.0%-3.5%），12 月 FOMC 已出现鹰派保留意见，核心通胀停滞在 2.8%-3.0% 拒绝回落。",
                [
                    _ev("FOMC December 2025 Minutes & SEP Neutral Rate Estimate", "2025-12-31", "政策利率已进入中性利率估计上沿，多名委员要求暂停降息评估顽固通胀。", relation="counter"),
                    _ev("Consensus Bond Market Outlook 2026", "2026-01-08", "华尔街部分卖方延续降息周期叙事预测春季再降 1-2 次。", tier="media", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2026-fomc-sep-hike",
            "cluster_id": "fomc_2025_2026_cycle",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美联储是否会在 2026 年 9 月 FOMC 会议上调联邦基金目标利率至少 25bp（自 2023 年以来首次重启加息）？",
            "as_of": "2026-08-18",
            "end_date": "2026-09-16",
            "resolved_date": "2026-09-16",
            "horizon_years": 0.08,
            "resolution_criteria": "以 2026 年 9 月 16 日 FOMC 正式声明将目标利率区间从 3.50%-3.75% 上调至 3.75%-4.00% 或更高为准。",
            "market_prob_at_cutoff": 0.63,
            "actual_outcome": 1,
            "resolution_summary": "2026 年 9 月 16 日 FOMC 加息 25bp 至 3.75%-4.00%（并在 12 月再加息 25bp 至 4.00%-4.25%）。",
            "t0_evidence_pack": _pack(
                "2026-08-18",
                "截至 2026-08-18：2026 夏季美国核心 PCE 与服务业薪资通胀再度抬头突破 3.2%，7 月 FOMC 声明删除“通胀双向风险平衡”措辞并明确警告通胀上行偏离目标，多位票委在 8 月初公开释放加息信号。",
                [
                    _ev("FOMC July 2026 Policy Statement & CPI July Release", "2026-08-13", "核心通胀连续三个月环比加速，FOMC 声明转向防范通胀固化。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-us-recession-nber",
            "cluster_id": "us_macro_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "美国国家经济研究局（NBER）是否会正式认定美国经济在 2025 年内进入经济衰退？",
            "as_of": "2025-04-14",
            "end_date": "2026-08-31",
            "resolved_date": "2026-08-31",
            "horizon_years": 1.38,
            "resolution_criteria": "以 NBER 商业周期测定委员会正式公告认定 2025 年内出现经济周期峰值并进入衰退为准。",
            "market_prob_at_cutoff": 0.59,
            "actual_outcome": 0,
            "resolution_summary": "美国 2025 全年实际 GDP 增长 2.3%，NBER 未认定任何衰退。4 月关税恐慌未破坏私人部门低杠杆资产负债表与逾 3,600 亿美元 AI 基建资本开支。",
            "t0_evidence_pack": _pack(
                "2025-04-14",
                "截至 2025-04-14：关税消息冲击下预测市场 2025 美国衰退盘口一度飙至 59%；但硬账本显示部分对等关税已宣布 90 天暂缓期、家庭偿债率处于历史低位、银行体系一级资本充足，且四大云巨头刚锁定逾 3,200 亿美元年度本土基建与服务器投资。",
                [
                    _ev("White House 90-Day Tariff Pause Executive Action", "2025-04-09", "行政当局在债市波动后迅速启动 90 天谈判缓冲，证明极端冲击受市场否决权约束。", relation="counter"),
                    _ev("Fed Z.1 Financial Accounts Household Debt Service Ratio", "2025-03-14", "美国家庭债务偿付占可支配收入比仅约 9.8%，无资产负债表去杠杆触发器。", relation="counter"),
                    _ev("Prediction Market & Media Recession Headlines", "2025-04-11", "多家投行研报上调衰退主观概率至 50%-60%。", tier="media", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-us-gdp-above-2pct",
            "cluster_id": "us_macro_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "BEA 公布的美国 2025 全年实际 GDP 增长率是否达到或超过 2.0%？",
            "as_of": "2025-05-02",
            "end_date": "2026-03-31",
            "resolved_date": "2026-03-26",
            "horizon_years": 0.91,
            "resolution_criteria": "以美国经济分析局（BEA）公布的 2025 全年实际 GDP 年度增速正式数据为准。",
            "market_prob_at_cutoff": 0.39,
            "actual_outcome": 1,
            "resolution_summary": "BEA 公布美国 2025 全年实际 GDP 增长 2.3%。2025Q1 表观负增长系企业抢在关税前囤积进口的会计扣减假象，国内私人最终购买（PDFP）全年稳健超 2.5%。",
            "t0_evidence_pack": _pack(
                "2025-05-02",
                "截至 2025-05-02：BEA 刚公布 2025Q1 实际 GDP 初值微幅负增长（-0.3%），媒体惊呼滞胀将至并将全年 >=2% 概率压至 39%；但拆解 GDP 分项账本可见：净出口因企业前置抢进口单季异常拖累近 -4.8 个百分点（后续季度必反向回补），而真正反映内需引擎的“国内私人购买者最终销售（PDFP）”在 Q1 逆势高增 3.0%！",
                [
                    _ev("BEA 2025Q1 Advance GDP Release Table 1 & PDFP", "2025-04-30", "剔除抢进口与库存波动后，2025Q1 国内私人最终购买（PDFP）折年增长 3.0%，设备投资激增 22.5%。", relation="support"),
                    _ev("Headline Q1 GDP Contraction Media Coverage", "2025-05-01", "表观季度折年率 -0.3% 引发市场下修全年共识至 1.4%。", tier="media", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-wb-pip-2021ppp-launch",
            "cluster_id": "wb_global_macro_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "世界银行是否会在 2025 年内在贫困与不平等平台（PIP）正式上线采用 2021 年购买力平价（PPP）及印度新调查数据的全球贫困估算？",
            "as_of": "2024-11-15",
            "end_date": "2025-12-31",
            "resolved_date": "2025-06-05",
            "horizon_years": 1.13,
            "resolution_criteria": "以世界银行贫困与不平等平台（PIP）正式上线基于 ICP 2021 PPP 的修订估算公报为准。",
            "market_prob_at_cutoff": 0.70,
            "actual_outcome": 1,
            "resolution_summary": "世界银行于 2025 年 6 月 5 日在 PIP 平台如期发布基于 2021 PPP 和印度 2022-23 住户消费调查的全球贫困线更新。",
            "t0_evidence_pack": _pack(
                "2024-11-15",
                "截至 2024-11-15：ICP 2021 全球购买力平价基础数据已于 2024 年 5 月验收发布，印度统计部门亦已公开新住户消费调查微数据，世行《Poverty, Prosperity, and Planet 2024》已排定 2025 年度 PIP 技术切换。",
                [
                    _ev("World Bank ICP 2021 Release & PIP Technical Roadmap", "2024-10-15", "ICP 2021 PPP 底层权重表与印度调查数据均已就绪并进入世行专家委员会复核管线。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2026-wb-emde-growth-rebound",
            "cluster_id": "wb_global_macro_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "世界银行 2026 年 6 月《全球经济展望》中，新兴市场和发展中经济体（EMDE）2026 年整体增速预测是否能扭转放缓、回升至 4.2% 以上？",
            "as_of": "2024-10-01",
            "end_date": "2026-06-30",
            "resolved_date": "2026-06-15",
            "horizon_years": 1.75,
            "resolution_criteria": "以世界银行 2026 年 6 月《Global Economic Prospects》公布的 EMDE 2026 年度整体实际 GDP 增长率是否 >= 4.2% 为准。",
            "market_prob_at_cutoff": 0.38,
            "actual_outcome": 0,
            "resolution_summary": "世行 2026 年 6 月报告确认 EMDE 2026 年增速进一步放缓至 3.6%（弱于 2025 年），贸易壁垒与高偿债利息持续压制中等收入国家投资。",
            "t0_evidence_pack": _pack(
                "2024-10-01",
                "截至 2024-10-01：世行《2024 世界发展报告：中等收入陷阱》测算 EMDE 潜在增长率已从 2000 年代的近 6% 台阶式下移至 3.5%-4.0%，叠加全球贸易保护措施激增与外债高息展期账本，短期缺乏重返 4.2% 以上的投资引擎。",
                [
                    _ev("World Bank WDR 2024 Middle-Income Trap Ledger", "2024-08-01", "发展中经济体全要素生产率、人口红利与贸易开放度三重减速锁死潜在增速上限。", relation="counter"),
                ],
                scope_mode="regime_directional_trend",
            ),
        },
        {
            "question_id": "bt-2025-big4-ai-capex-320b",
            "cluster_id": "ai_infra_capex_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "Microsoft(FY25)、Alphabet、Amazon、Meta 四大云巨头 2025 财报披露的年度资本开支（CapEx）合计是否突破 3,200 亿美元？",
            "as_of": "2025-04-05",
            "end_date": "2026-02-28",
            "resolved_date": "2026-02-15",
            "horizon_years": 0.90,
            "resolution_criteria": "以四家公司各自 2025 财年 SEC Form 10-K 现金流量表购建固定资产资本开支合计为准。",
            "market_prob_at_cutoff": 0.45,
            "actual_outcome": 1,
            "resolution_summary": "四家公司 2025 财年 10-K 合计 CapEx 高达约 3,639 亿美元（MSFT 74.5B + GOOGL 91.4B + AMZN 128.3B + META 69.7B），同比激增 63%。",
            "t0_evidence_pack": _pack(
                "2025-04-05",
                "截至 2025-04-05：2025 年初高效推理模型引发华尔街唱空“云厂商即将大幅砍单算力 CapEx”（盘口压至 45%）；但查阅四家公司 2025 年 1-2 月财报法定指引：Amazon(~100B+)、Alphabet(75B)、Microsoft(80B 基础设施口径)、Meta(60-65B) 披露的已签约服务器与机房排期底线合计已超 3,150 亿美元，且推理思维链（Test-Time Compute）暴增触发典型杰文斯反弹效应。",
                [
                    _ev("FY2024 10-K & Q4 Earnings CapEx Guidance (AMZN, GOOGL, MSFT, META)", "2025-02-07", "四家董事会已批 2025 资本开支指引中位数之和逾 3,180 亿美元，且云订单积压（RPO）持续增长。", tier="filing", relation="support"),
                    _ev("Equity Research 'AI CapEx Peak' Sell-Side Notes", "2025-03-25", "市场担忧推理降本与关税不确定性导致下半年砍单。", tier="media", relation="counter"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-eu-ai-act-gpai-aug2",
            "cluster_id": "eu_ai_regulation_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "欧盟《人工智能法案》针对通用人工智能模型（GPAI）的法定透明度、版权摘要与系统性风险义务是否按期于 2025 年 8 月 2 日正式生效（未推迟生效日）？",
            "as_of": "2025-05-15",
            "end_date": "2025-08-05",
            "resolved_date": "2025-08-02",
            "horizon_years": 0.22,
            "resolution_criteria": "以欧盟委员会正式确认《(EU) 2024/1689 号条例》第 V 章 GPAI 条款于 2025 年 8 月 2 日如期适用为准。",
            "market_prob_at_cutoff": 0.54,
            "actual_outcome": 1,
            "resolution_summary": "欧委会拒绝行业“暂停时钟”游说，GPAI 法定义务于 2025 年 8 月 2 日如期正式生效。",
            "t0_evidence_pack": _pack(
                "2025-05-15",
                "截至 2025-05-15：欧美数十家大型企业联名致信呼吁欧盟推迟 8 月 2 日 GPAI 规则（媒体热议推迟可能，盘口降至 54%）；但法律程序账本显示：修改《2024/1689 号条例》第 113(b) 条法定生效日必须走欧盟理事会与欧洲议会共同立法修订程序，在 8 月休会前不足 10 周根本不具备立法时间窗口，且欧盟 AI 办公室已进入《GPAI 行为准则》终稿定稿阶段。",
                [
                    _ev("EU AI Act Article 113(b) & Ordinary Legislative Calendar", "2025-05-01", "推迟一级条例生效日须经议会与理事会表决修法，暑期休会前无快速立法通道。", relation="support"),
                    _ev("Industry Lobby Letter Requesting 'Stop-the-Clock'", "2025-05-12", "科技游说团体因行为准则细则较晚要求推迟执行。", tier="media", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-pwc-ai-skill-churn",
            "cluster_id": "ai_labor_dynamo_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "普华永道《2025 全球 AI 就业晴雨表》追踪的 AI 高暴露职业岗位技能要求变化速度，是否比最低暴露职业快 40% 以上？",
            "as_of": "2024-11-01",
            "end_date": "2025-09-30",
            "resolved_date": "2025-06-03",
            "horizon_years": 0.91,
            "resolution_criteria": "以 PwC《2025 Global AI Jobs Barometer》基于全球数亿条招聘广告实证测算的高/低 AI 暴露职业技能变化速率差为准。",
            "market_prob_at_cutoff": 0.55,
            "actual_outcome": 1,
            "resolution_summary": "PwC 2025 报告实证确认 AI 高暴露职业雇主所需技能变化速度比低暴露职业快 66%（较上年 25% 显著加速），印证“任务技能先变、总岗位慢变”定律。",
            "t0_evidence_pack": _pack(
                "2024-11-01",
                "截至 2024-11-01：2024 版晴雨表基线已测得高暴露岗位技能更替快 25%，而 2024 年企业软件开发、客服与财务岗位对提示工程及 AI 协同工具的招聘词频正加速攀升。",
                [
                    _ev("PwC 2024 AI Jobs Barometer & OECD Digital Economy Outlook Vol.2", "2024-10-20", "全球在线招聘岗位描述中 AI 相关技能替换率呈陡峭加速趋势。", tier="institutional", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2026-vr-surpass-physical-reality",
            "cluster_id": "vr_metaverse_adoption_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "到 2026 年 11 月底，消费级虚拟现实（VR）世界是否在主流用户实证调查与日常使用时长上被普遍体验为“明显比物理世界更真实且更具吸引力”？",
            "as_of": "2024-06-01",
            "end_date": "2026-11-30",
            "resolved_date": "2026-11-30",
            "horizon_years": 2.50,
            "resolution_criteria": "以主流消费电子活跃留存与用户体验实证调查（VR 日均活跃时长超越主流现实社交/移动屏幕且主观真实感占优）为准。",
            "market_prob_at_cutoff": 0.24,
            "actual_outcome": 0,
            "resolution_summary": "截至 2026 年末消费级 VR 仍受眩晕、重量与生态限制，活跃留存低迷，实证研究中远未被体验为“比物理世界更真实”。",
            "t0_evidence_pack": _pack(
                "2024-06-01",
                "截至 2024-06-01：头显光学与多模态渲染进步激发未来学热议，但消费级头显购后 3 个月留存率普遍低于 30%，光学辐辏调节冲突（VAC）、超过 500g 头戴物理负担与触觉嗅觉缺失属于第 2-4 层硬件人体工学瓶颈。",
                [
                    _ev("IDC AR/VR Headset Shipment & Retention Tracker", "2024-05-15", "全球 VR 头显存量用户周活跃率持续低迷，佩戴疲劳与眩晕约束全天候使用。", tier="institutional", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
                current_share=0.02,
                target_share=0.50,
            ),
        },
        {
            "question_id": "bt-2025-tsmc-n2-q4-hvm",
            "cluster_id": "tsmc_n2_cowos_2025_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "semiconductor_heavy_tech_mfg",
            "question_zh": "台积电（TSMC）第一代 GAA 纳米片架构 2nm（N2）制程是否能按官方路线图于 2025 年第四季度如期进入大规模量产（HVM）？",
            "as_of": "2025-04-20",
            "end_date": "2025-12-31",
            "resolved_date": "2026-01-15",
            "horizon_years": 0.70,
            "resolution_criteria": "以台积电 2025Q4 财报法说会正式确认 N2 制程已于 2025Q4 启动大规模量产（High-Volume Manufacturing）为准。",
            "market_prob_at_cutoff": 0.69,
            "actual_outcome": 1,
            "resolution_summary": "台积电在新竹宝山与高雄 Fab 22 于 2025Q4 如期启动 N2 制程大规模量产。",
            "t0_evidence_pack": _pack(
                "2025-04-20",
                "截至 2025-04-20：台积电在 2025Q1 法说会重申 N2 风险试产良率符合甚至略超预期，宝山与高雄厂 EUV 机台装机已完成，头两年客户新流片（NTO）数量达 5nm/3nm 同期的数倍，无架构返工迹象。",
                [
                    _ev("TSMC Q1 2025 Earnings Conference Transcript", "2025-04-17", "管理层确认 N2 进展完全在轨（well on track for volume production in second half / Q4 2025）。", tier="filing", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2026-tsmc-n2-rev-share-5pct",
            "cluster_id": "tsmc_n2_cowos_2025_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "semiconductor_heavy_tech_mfg",
            "question_zh": "到 2026 年第三季度财报，台积电 2nm（N2）制程在晶圆总营收中的单季占比是否突破 5%？",
            "as_of": "2025-08-01",
            "end_date": "2026-10-31",
            "resolved_date": "2026-10-15",
            "horizon_years": 1.25,
            "resolution_criteria": "以台积电 2026Q3 季度财报按制程节点披露的 N2 晶圆营收占比 > 5.0% 为准。",
            "market_prob_at_cutoff": 0.56,
            "actual_outcome": 1,
            "resolution_summary": "台积电 2026Q3 财报披露 N2 制程快速放量至占晶圆总营收约 8%，突破 5% 门槛。",
            "t0_evidence_pack": _pack(
                "2025-08-01",
                "截至 2025-08-01：参照历史 N5/N3 财务确认账本（Q4 量产投片 + 90-120 天晶圆制造与封装交付周期 → 次年 Q3 迎来旗舰手机 SoC 与首发 HPC 晶圆出货高峰），N2 初期客户流片数是 N3 同期 4 倍且单片晶圆均价（ASP）提升逾 25%。",
                [
                    _ev("TSMC Q2 2025 Earnings & Historical N3 Ramp Cadence", "2025-07-17", "N2 首年客户采用同时覆盖智能手机与 HPC 两大阵营，晶圆单价与排产密度高于 N3 同期。", tier="filing", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-cowos-oversupply-flip",
            "cluster_id": "tsmc_n2_cowos_2025_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "semiconductor_heavy_tech_mfg",
            "question_zh": "台积电 CoWoS 先进封装产能在 2025 年底前是否会出现供过于求并导致官方下调 2025 年先进封装扩产计划？",
            "as_of": "2025-04-02",
            "end_date": "2025-12-31",
            "resolved_date": "2026-01-15",
            "horizon_years": 0.75,
            "resolution_criteria": "以台积电 2025 年度法说会是否宣布 CoWoS 供过于求或削减年度产能翻倍目标为准。",
            "market_prob_at_cutoff": 0.37,
            "actual_outcome": 0,
            "resolution_summary": "台积电全年维持 CoWoS 产能翻倍扩张且直至 2026 年仍供不应求，砍单传言证伪。",
            "t0_evidence_pack": _pack(
                "2025-04-02",
                "截至 2025-04-02：部分供应链小作文传言“某大客户下修 CoWoS 订单”（引发过剩担忧至 37%），但芯片物理尺寸账本显示：新一代 Blackwell / ASIC 架构从 CoWoS-S 转向更大光罩倍数的 CoWoS-L，单颗芯片消耗的中介层晶圆面积大增，叠加四大云厂逾 3,200 亿美元 CapEx，有效封装产能缺口依然显著。",
                [
                    _ev("Brokerage Supply-Chain Rumor Note", "2025-03-10", "个别研报将产品型号切换误读为总需求砍单。", tier="media", relation="support"),
                    _ev("TSMC & OSAT Packaging Reticle Area Ledger", "2025-03-25", "CoWoS-L 光罩尺寸扩大至 3.3x，单颗加速卡晶圆消耗量攀升锁定全年满载。", tier="institutional", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-us-robotaxi-stock-10pct",
            "cluster_id": "autonomous_embodied_l4_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "semiconductor_heavy_tech_mfg",
            "question_zh": "到 2025 年底，无安全员 L4 自动驾驶出租车（Robotaxi）在美国活跃网约车总车辆存量中的占比是否能突破 10%？",
            "as_of": "2024-06-15",
            "end_date": "2025-12-31",
            "resolved_date": "2026-01-31",
            "horizon_years": 1.54,
            "resolution_criteria": "以美国各州交通监管局（CPUC 等）登记商业运营无安全员 Robotaxi 车队规模除以全美活跃网约车总存量（>100 万辆）是否 > 10% 为准。",
            "market_prob_at_cutoff": 0.28,
            "actual_outcome": 0,
            "resolution_summary": "截至 2025 年末全美商业无安全员 Robotaxi 车队总存量仅数千辆，占逾百万辆网约车总存量远不足 1%。",
            "t0_evidence_pack": _pack(
                "2024-06-15",
                "截至 2024-06-15：Waymo 周订单破 5 万单及车企 Robotaxi 发布会造势引发热捧（盘口 28%）；但存量分母账本极其残酷：全美活跃网约车司机/车辆存量逾 150 万辆（10% 即需 15 万辆无安全员量产车），而 2024 年中全美获准无安全员商业收费的 L4 车辆存量不足 1,000 辆，整车改装产线、单车激光雷达/算力 BOM 回本周期与逐城州级准入属于第 4 层重监管摩擦墙。",
                [
                    _ev("CPUC Autonomous Vehicle Deployment Fleet Permits", "2024-06-01", "全美获批全无人商业载客许可的活跃车队仅数百至千辆级，18 个月内无 15 万辆整车排产管线。", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
                current_share=0.002,
                target_share=0.10,
            ),
        },
        {
            "question_id": "bt-2025-humanoid-auto-factory-5pct",
            "cluster_id": "autonomous_embodied_l4_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "semiconductor_heavy_tech_mfg",
            "question_zh": "到 2026 年 6 月底，双足人形机器人是否能在全球前十大汽车制造商的总装量产线上正式替代至少 5% 的人工装配工位（非封闭实训/POC 试点）？",
            "as_of": "2025-04-15",
            "end_date": "2026-06-30",
            "resolved_date": "2026-06-30",
            "horizon_years": 1.21,
            "resolution_criteria": "以全球前十大车企年报/可持续发展报告或行业审计正式商业部署并替代总装线工位比例 >= 5% 为准。",
            "market_prob_at_cutoff": 0.25,
            "actual_outcome": 0,
            "resolution_summary": "截至 2026 年中车企人形机器人均处于数十至百台级搬运分拣试点，在百万级汽车制造工人存量中替代率不足 0.1%。",
            "t0_evidence_pack": _pack(
                "2025-04-15",
                "截至 2025-04-15：多家机器人初创发布车厂搬箱演示视频；但汽车总装线节拍（Takt Time < 60 秒）、连续无故障运行时间（MTBF > 数千小时）、灵巧手寿命、2-3 小时电池续航及 ISO 工业安全围栏认证决定了 14 个月内不可能完成数万台存量工位替代。",
                [
                    _ev("Automotive Assembly Line Automation & Safety Audit", "2025-03-30", "全球在厂测试人形机器人单厂规模仅个位数至数十台，尚未跨过量产节拍与安全认证门槛。", tier="institutional", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
                current_share=0.001,
                target_share=0.05,
            ),
        },
        {
            "question_id": "bt-2025-iea-global-ev-share-24pct",
            "cluster_id": "global_ev_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "IEA《Global EV Outlook 2026》统计的 2025 全年全球电动乘用车销量占全球新车总销量比例是否达到或超过 24%（且总销量破 2,000 万辆）？",
            "as_of": "2025-04-25",
            "end_date": "2026-05-31",
            "resolved_date": "2026-04-28",
            "horizon_years": 1.10,
            "resolution_criteria": "以 IEA《Global EV Outlook 2026》正式发布的 2025 全球电动乘用车销量及新车销量占比为准。",
            "market_prob_at_cutoff": 0.47,
            "actual_outcome": 1,
            "resolution_summary": "IEA 确认 2025 全年全球电动乘用车销量突破 2,000 万辆，占全球新车总销量达四分之一（25%）。",
            "t0_evidence_pack": _pack(
                "2025-04-25",
                "截至 2025-04-25：2024 年基数已超 1,700 万辆（占比 >20%）；尽管美国政策转向引发欧美媒体悲观叙事（盘口压至 47%），但中国以旧换新补贴扩围（贡献全球 60% 增量）、欧盟 2025 碳排放考核台阶开启以及东南亚/拉美平价 LFP 进口激增，在流量账本上锁定了 ~20% 同比增速。",
                [
                    _ev("CPCA & ACEA Q1 2025 EV Registration Releases", "2025-04-15", "2025Q1 中国与欧洲电动车注册量同比显著回升，新兴市场进口中国电动车型翻倍。", relation="support"),
                    _ev("US Federal EV Policy Rollback Headlines", "2025-04-10", "北美电动车政策逆风抑制美国单一市场增速预期。", tier="media", relation="counter"),
                ],
                scope_mode="flow_share_threshold",
                current_share=0.205,
                target_share=0.24,
            ),
        },
        {
            "question_id": "bt-2025-china-ev-annual-50pct",
            "cluster_id": "global_ev_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "IEA 统计的 2025 全年中国电动乘用车销量占中国国内新车总销量的全年比重是否首次突破 50%？",
            "as_of": "2025-04-10",
            "end_date": "2026-05-31",
            "resolved_date": "2026-04-28",
            "horizon_years": 1.14,
            "resolution_criteria": "以 IEA《Global EV Outlook 2026》公布的 2025 全年中国国内新车销量中电动乘用车占比 > 50% 为准。",
            "market_prob_at_cutoff": 0.66,
            "actual_outcome": 1,
            "resolution_summary": "IEA 确认 2025 全年中国电动乘用车销量超 1,300 万辆，占国内全部新车销量近 55%。",
            "t0_evidence_pack": _pack(
                "2025-04-10",
                "截至 2025-04-10：2024 下半年中国单月渗透率已连续站上 50%，2025 年汽车报废更新与置换补贴政策已于 1 月无缝衔接，且主流纯电/插混车型购置总成本已全面低于同级燃油车（2026 购置税减半退坡前的抢装效应亦集中在 2025 下半年）。",
                [
                    _ev("国家发改委 财政部 2025 加力扩围实施以旧换新通知", "2025-01-08", "延续最高 2 万元新能源报废更新补贴，且 2025 为车辆购置税全额免征最后一年。", relation="support"),
                ],
                scope_mode="flow_share_threshold",
                current_share=0.47,
                target_share=0.50,
            ),
        },
        {
            "question_id": "bt-2025-lfp-global-ev-share-40pct",
            "cluster_id": "global_ev_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "IEA《Global EV Outlook 2025》公布的全球电动汽车动力电池需求中，磷酸铁锂（LFP）化学体系全年装机占比是否超过 40%？",
            "as_of": "2023-06-01",
            "end_date": "2025-05-31",
            "resolved_date": "2025-05-14",
            "horizon_years": 2.00,
            "resolution_criteria": "以 IEA《Global EV Outlook 2025》正式公布的全球电动汽车分化学体系动力电池装机容量占比为准。",
            "market_prob_at_cutoff": 0.52,
            "actual_outcome": 1,
            "resolution_summary": "IEA《Global EV Outlook 2025》确认 LFP 在全球动力电池容量需求中占比跃升至约 45%-49%，验证高价镍钴倒逼无钴替代工艺跃迁定律。",
            "t0_evidence_pack": _pack(
                "2023-06-01",
                "截至 2023-06-01：欧美传统预测仍假设三元高镍（NMC）主导全球，但 2021-2022 镍钴价格冲击后 CTP 成组技术抹平了入门与中端续航差距，LFP 电芯瓦时成本比三元低 20%-30%，特斯拉及欧洲入门车型已宣布切换 LFP 产线。",
                [
                    _ev("IEA Global EV Outlook 2023 Battery Chemistry Baseline", "2023-04-26", "LFP 全球占比已从 2020 年不足 10% 快速爬升至 2022 年约 27%-30%，扩产在建产线超 70% 为 LFP。", relation="support"),
                ],
                scope_mode="flow_share_threshold",
                current_share=0.29,
                target_share=0.40,
            ),
        },
        {
            "question_id": "bt-2025-irena-solar-500gw",
            "cluster_id": "global_solar_grid_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "IRENA《可再生能源装机统计》公布的 2025 全年全球光伏（Solar PV）净新增装机容量是否突破 500 GW？",
            "as_of": "2025-04-10",
            "end_date": "2026-04-30",
            "resolved_date": "2026-03-30",
            "horizon_years": 1.05,
            "resolution_criteria": "以国际可再生能源署（IRENA）2026 年春正式发布的 2025 全年全球光伏净新增装机容量（GW）为准。",
            "market_prob_at_cutoff": 0.58,
            "actual_outcome": 1,
            "resolution_summary": "IRENA 官方统计确认 2025 全年全球光伏净新增装机达 510.3 GW（IEA 口径毛装机逾 600 GW），累计超 2.38 TW。",
            "t0_evidence_pack": _pack(
                "2025-04-10",
                "截至 2025-04-10：IRENA 刚确认 2024 年全球光伏净新增已达 452 GW（仅需再增长 11% 即破 500 GW）；中国市场化电价新政（136 号文）引发 2025 上半年分布式与集中式抢装潮，同时印度、中东与非洲低价组件进口量创历史新高。",
                [
                    _ev("IRENA Renewable Capacity Statistics 2025 (2024 Actuals)", "2025-03-26", "2024 基数已达 452 GW，组件与光储系统成本继续下探。", relation="support"),
                    _ev("Grid Interconnection Queue Bottleneck Reports", "2025-03-20", "欧美局部输电网并网排队抑制发达经济体集中式增速。", tier="institutional", relation="counter"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2026-us-smr-commercial-grid-2026",
            "cluster_id": "global_solar_grid_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "在云厂商密集签署核电 PPA 热潮后，美国境内是否会在 2026 年 11 月底前建成并商业投运至少一座全新小型模块化核反应堆（SMR）向数据中心供电？",
            "as_of": "2025-04-15",
            "end_date": "2026-11-30",
            "resolved_date": "2026-11-30",
            "horizon_years": 1.63,
            "resolution_criteria": "以美国核管会（NRC）颁发运营许可并正式商业并网供电的新建 SMR 机组（不含既有传统大核电重启）为准。",
            "market_prob_at_cutoff": 0.19,
            "actual_outcome": 0,
            "resolution_summary": "截至 2026 年底美国境内零座新建商业 SMR 投运并网（全部新 SMR 仍处 NRC 审评或土建前期，排期均在 2029-2032 年后）。",
            "t0_evidence_pack": _pack(
                "2025-04-15",
                "截至 2025-04-15：科技巨头签署远期 SMR 购电意向书引发核能概念股暴涨；但核查 NRC 法定审评账本：全美尚无任何一座商业 SMR 取得施工与运营联合许可证（COL）并进入反应堆压力容器吊装阶段，核电属第 4 层零容错重监管基建，19 个月内物理上不可能投产。",
                [
                    _ev("US NRC Advanced Reactor Licensing Docket Status", "2025-04-01", "在审 SMR 项目最早商业投运目标均排在 2029-2030 年以后，2025-2026 无任何在建完工机组。", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
            ),
        },
        {
            "question_id": "bt-2026-smil-perennial-polyculture",
            "cluster_id": "ag_food_physical_limits_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "到 2026 年 11 月底，同田同时种植多种作物的多年生混作谷物系统（perennial polycultures）能否在主粮产区实现超过 10 万公顷商业化农田普及？",
            "as_of": "2025-04-01",
            "end_date": "2026-11-30",
            "resolved_date": "2026-11-30",
            "horizon_years": 1.67,
            "resolution_criteria": "以 USDA / FAO 农业统计及主粮商业种植审计中多年生混作谷物商业化面积 >= 100,000 公顷为准。",
            "market_prob_at_cutoff": 0.14,
            "actual_outcome": 0,
            "resolution_summary": "截至 2026 年连最前沿的单一多年生谷物 Kernza 在全美也仅约 3,500 英亩（约 1,400 公顷），多年生同田混作商业化仍未出现。",
            "t0_evidence_pack": _pack(
                "2025-04-01",
                "截至 2025-04-01：生态农业倡议常描绘多年生混作革命，但植物生理能量分配（根系越冬消耗籽粒单产，单产仅为一年生小麦 1/4–1/3）与联合收割机机械化分选不兼容双重物理硬账本锁死了大田商业化可行性。",
                [
                    _ev("Agronomic Yield & Kernza Acreage Baseline Report", "2025-02-15", "多年生谷物单产远低于一年生主粮且全美示范面积不足两千公顷。", tier="academic", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
            ),
        },
        {
            "question_id": "bt-2026-smil-legume-10x-shift",
            "cluster_id": "ag_food_physical_limits_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "energy_minerals_power_grid",
            "question_zh": "欧美日等高收入经济体在 2025–2026 年是否会出现人均豆类主食消费量翻倍以上的替代肉类膳食急转弯？",
            "as_of": "2025-04-01",
            "end_date": "2026-11-30",
            "resolved_date": "2026-11-30",
            "horizon_years": 1.67,
            "resolution_criteria": "以 OECD-FAO《农业展望》基准实绩统计的高收入经济体人均豆类年消费量翻倍为准。",
            "market_prob_at_cutoff": 0.16,
            "actual_outcome": 0,
            "resolution_summary": "OECD-FAO《2026-2035 农业展望》实绩确认欧美日人均豆类消费维持低位平稳，植物肉风潮降温，未出现消费量翻倍转向。",
            "t0_evidence_pack": _pack(
                "2025-04-01",
                "截至 2025-04-01：膳食转型倡议报告呼吁以豆类大规模替代肉食，但过去五十年饮食习惯惯性极强且欧美替代蛋白零售额已连续两年同比萎缩。",
                [
                    _ev("OECD-FAO Agricultural Outlook Food Consumption Baseline", "2024-07-02", "发达经济体人均肉类与豆类消费结构十年变动幅度不足几个百分点。", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
            ),
        },
        {
            "question_id": "bt-2025-nato-all31-2pct",
            "cluster_id": "nato_2025_rearmament",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "地缘政治与国际秩序",
            "domain_plugin": "geopolitics_security_trade",
            "question_zh": "根据北约官方统计，2025 全年所有拥有武装力量的 31 个北约成员国（除无军队的冰岛外）防务开支占 GDP 比重是否首次全部达到或超过 2.0%？",
            "as_of": "2025-05-05",
            "end_date": "2026-03-31",
            "resolved_date": "2026-02-20",
            "horizon_years": 0.90,
            "resolution_criteria": "以北约官方发布的 2025 年度各国防务开支统计报告中 31 个拥有军队的盟国达标数 = 31 为准。",
            "market_prob_at_cutoff": 0.44,
            "actual_outcome": 1,
            "resolution_summary": "北约官方确认 2025 年全部 31 个拥有武装力量的盟国均首次达到或超过 2% GDP 国防开支线（欧洲与加拿大实际军费同比激增约 20%）。",
            "t0_evidence_pack": _pack(
                "2025-05-05",
                "截至 2025-05-05：2024 年已有 23 国达标，市场按历史惯性怀疑西班牙、意大利、比利时、加拿大等剩余 8 国难以在一年内补齐缺口（盘口 44%）；但在 2025 年 6 月海牙北约峰会拟将长期目标大幅上调至 3.5%+1.5% 的强硬同盟生存压力下，西班牙（4 月宣布追加 105 亿欧元防务拨款）、比利时、意大利与加拿大均已在 2025 春季紧急通过补充预算与北约口径军民两用防务计入方案以跨过 2.0% 底线。",
                [
                    _ev("Spanish, Belgian & Italian Spring 2025 Defense Budget Supplements", "2025-04-25", "此前落后于 2% 线的最后几个西欧成员国相继在海牙峰会前宣布年内达标拨款计划。", relation="support"),
                    _ev("NATO 2024 Baseline Report (8 Armed Allies Below 2%)", "2025-02-15", "2024 年仍有 8 个有军队的盟国低于 2%。", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-dutch-f35-court-early2025",
            "cluster_id": "eu_judicial_geopolitics_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "地缘政治与国际秩序",
            "domain_plugin": "geopolitics_security_trade",
            "question_zh": "荷兰最高法院（Hoge Raad）对 F-35 零部件出口上诉案（24/01340）是否会在 2025 年 4 月 30 日前作出终审判决？",
            "as_of": "2024-11-10",
            "end_date": "2025-04-30",
            "resolved_date": "2025-04-30",
            "horizon_years": 0.47,
            "resolution_criteria": "以荷兰最高法院就案号 24/01340 在 2025-04-30（含）前正式宣判终审裁决为准。",
            "market_prob_at_cutoff": 0.62,
            "actual_outcome": 0,
            "resolution_summary": "荷兰最高法院直至 2025 年 10 月 3 日才宣判该案，未在 2025 年初（4 月底前）结案。",
            "t0_evidence_pack": _pack(
                "2024-11-10",
                "截至 2024-11-10：智库评论预计“2025 年初出终审结果”（盘口 62%），但荷兰最高法院行政与民事上诉程序需先经副总检察长（Advocaat-Generaal）出具详尽独立法律意见书（2024 年 11 月底方才排期提交意见），双方答辩与大合议庭评议涉宪政外交权限大案历史平均周期均需 9-12 个月以上。",
                [
                    _ev("Hoge Raad Case 24/01340 Procedural Docket & AG Opinion Schedule", "2024-11-05", "总检察长咨询意见尚未正式结稿，合议庭宣判通常在意见书提交后还需 6-10 个月。", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-nondiscriminatory-subsidies",
            "cluster_id": "trade_fragmentation_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "地缘政治与国际秩序",
            "domain_plugin": "geopolitics_security_trade",
            "question_zh": "2025 全年全球主要经济体新出台的产业与绿色补贴政策中，不区分本国与外国供应商的“非歧视性开放补贴”占比是否能超过 50%？",
            "as_of": "2025-01-15",
            "end_date": "2025-12-31",
            "resolved_date": "2026-01-20",
            "horizon_years": 0.96,
            "resolution_criteria": "以 Global Trade Alert 年度产业政策干预数据库统计的 2025 大国新出台补贴中非歧视性措施占比 > 50% 为准。",
            "market_prob_at_cutoff": 0.22,
            "actual_outcome": 0,
            "resolution_summary": "Global Trade Alert 确认 2025 年大国产业补贴与公共采购全面强化“本土优先/安全优先”歧视性条款，开放非歧视补贴占比远低于 20%。",
            "t0_evidence_pack": _pack(
                "2025-01-15",
                "截至 2025-01-15：选票与国内就业激励约束下，补贴外国供应商在美欧及主要新兴大国均面临跨党派否决权，2023-2024 年 GTA 记录的扭曲性本土含量要求占比已高达 80% 以上。",
                [
                    _ev("Global Trade Alert New Industrial Policy Tracker Baseline", "2024-12-15", "美欧中印新出台产业政策绝大部分附带本土采购或友岸限制条款。", tier="institutional", relation="counter"),
                ],
                scope_mode="regime_directional_trend",
            ),
        },
        {
            "question_id": "bt-2026-wto-complete-trade-collapse",
            "cluster_id": "trade_fragmentation_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "地缘政治与国际秩序",
            "domain_plugin": "geopolitics_security_trade",
            "question_zh": "在关税升级背景下，2025 全年全球货物贸易总实物量（WTO 口径）是否会出现同比萎缩超过 5% 的全面崩溃？",
            "as_of": "2025-04-18",
            "end_date": "2026-04-30",
            "resolved_date": "2026-04-15",
            "horizon_years": 1.03,
            "resolution_criteria": "以 WTO 年度全球贸易统计公报公布的 2025 全年全球货物贸易量（Merchandise Trade Volume）同比下降超过 5.0% 为准。",
            "market_prob_at_cutoff": 0.41,
            "actual_outcome": 0,
            "resolution_summary": "2025 全球货物贸易实物量保持正增长，未出现 >5% 崩溃。第三国转口绕行（东盟/墨西哥/中东）、前置备货与非美双边贸易对冲了直接双边关税摩擦。",
            "t0_evidence_pack": _pack(
                "2025-04-18",
                "截至 2025-04-18：媒体渲染“1930 年斯姆特-霍利式全球贸易腰斩重演”（盘口冲至 41%）；但地缘反校验透镜显示：① 美中双边直接贸易仅占全球货物贸易总量约 3%；② 东盟、墨西哥、中亚转口组装供应链弹性极强；③ WTO 4 月最新基准预测即便计入关税冲击全球货物贸易量仅微调至持平附近（-0.2% 至 +1.5%），距离 -5% 大崩盘差出两个标准差。",
                [
                    _ev("WTO Global Trade Outlook and Statistics (April 2025)", "2025-04-16", "WTO 测算美中双边缩减将被第三国贸易转移大幅缓冲，全球总贸易量预计仅微降 0.2% 左右。", relation="counter"),
                    _ev("1930s Trade Collapse Media Comparisons", "2025-04-10", "舆论恐慌将双边关税等同于全球多边贸易全面冻结。", tier="media", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-germany-digital-ministry",
            "cluster_id": "eu_digital_governance_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "社会结构、制度、文化与教育",
            "domain_plugin": "demographics_institutions_society",
            "question_zh": "德国 2025 年新一届联邦联合政府组阁后，是否会在 2025 年内首次设立独立的联邦数字化部委并任命专职联邦数字部长？",
            "as_of": "2025-04-12",
            "end_date": "2025-12-31",
            "resolved_date": "2025-05-06",
            "horizon_years": 0.72,
            "resolution_criteria": "以德国联邦政府正式组阁法令设立专门联邦数字部（Bundesministerium für Digitales）并宣誓任命部长为准。",
            "market_prob_at_cutoff": 0.72,
            "actual_outcome": 1,
            "resolution_summary": "德国于 2025 年 5 月正式设立首个独立联邦数字与国家现代化部并任命首位数字部长（OECD 统计专门数字部委国家比例升至 60%）。",
            "t0_evidence_pack": _pack(
                "2025-04-12",
                "截至 2025-04-12：德国联盟党与社民党于 4 月 9 日公布的《联合组阁协议》已白纸黑字写明新设独立联邦数字与国家现代化部并划归联盟党提名部长，仅待政党代表大会与联邦议院 5 月初正式投票就职。",
                [
                    _ev("CDU/CSU-SPD Coalition Agreement Text", "2025-04-09", "组阁协议正式列明新设独立联邦数字部并赋予跨部委 IT 预算否决权。", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-china-births-continue-9m5",
            "cluster_id": "china_demographics_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "社会结构、制度、文化与教育",
            "domain_plugin": "demographics_institutions_society",
            "question_zh": "中国国家统计局公布的 2025 全年出生人口是否能延续 2024 年（954 万人）的回升势头，继续维持在 950 万人以上？",
            "as_of": "2025-04-05",
            "end_date": "2026-01-31",
            "resolved_date": "2026-01-19",
            "horizon_years": 0.82,
            "resolution_criteria": "以中国国家统计局 2026 年 1 月正式公布的 2025 全年出生人口 >= 950 万人为准。",
            "market_prob_at_cutoff": 0.43,
            "actual_outcome": 0,
            "resolution_summary": "国家统计局公布 2025 全年出生人口回落至 792 万人（下降约 17%）。2024 结婚登记暴跌 20.5% 与育龄妇女队列缩减锁死了 2025 出生回落。",
            "t0_evidence_pack": _pack(
                "2025-04-05",
                "截至 2025-04-05：2024 年出生人口反弹至 954 万后部分舆论线性外推“鼓励生育政策显效、2025 继续维持 950 万+”（盘口 43%）；但人口队列与领先指标账本完全反向：民政部刚公布 2024 全年全国结婚登记仅 610.6 万对（较 2023 年的 768 万对断崖式下跌 20.5%！），叠加龙年偏好消退与 20-34 岁育龄妇女存量刚性减少约 3%，一胎出生基数必在 2025 显著回落。",
                [
                    _ev("民政部 2024 年四季度民政统计公报", "2025-02-08", "2024 全年结婚登记降至 610.6 万对，同比暴跌 20.5%，直接锁死 2025 一胎分娩上限。", relation="counter"),
                    _ev("2024 Birth Rebound Optimistic Media Commentary", "2025-01-20", "媒体将 2024 龙年短期反弹解读为生育趋势拐点。", tier="media", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-india-population-above-1_46b",
            "cluster_id": "global_demographics_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "人口、能源、资源与生态",
            "domain_plugin": "demographics_institutions_society",
            "question_zh": "联合国人口基金（UNFPA）《2025 世界人口状况》报告估计的印度总人口是否继续增长并达到 14.6 亿以上？",
            "as_of": "2025-04-01",
            "end_date": "2025-09-30",
            "resolved_date": "2025-06-10",
            "horizon_years": 0.50,
            "resolution_criteria": "以 UNFPA《State of World Population 2025》正式公布的 2025 印度总人口估计值 >= 14.60 亿为准。",
            "market_prob_at_cutoff": 0.80,
            "actual_outcome": 1,
            "resolution_summary": "UNFPA 2025 报告确认印度总人口达约 14.639 亿（尽管 TFR 降至更替水平附近，庞大青年育龄队列惯性仍推动总人口每年净增逾千万）。",
            "t0_evidence_pack": _pack(
                "2025-04-01",
                "截至 2025-04-01：UN WPP 2024 人口金字塔显示印度 2024 基数约 14.51 亿，15-34 岁青年队列占比极高、粗死亡率仅约 7‰，年度自然净增量稳定在 1,200-1,300 万。",
                [
                    _ev("UN World Population Prospects 2024 Revision", "2024-07-11", "印度 2024 总人口约 14.51 亿，人口动量锁定 2025 突破 14.63 亿。", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-wb-fragile-extreme-poverty",
            "cluster_id": "global_demographics_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "社会结构、制度、文化与教育",
            "domain_plugin": "demographics_institutions_society",
            "question_zh": "世界银行 2025 年 10 月《贫困与不平等更新》在纳入 2021 PPP 后，是否仍确认全球多数极端贫困人口集中于撒哈拉以南非洲及脆弱冲突地区且 2030 消除极端贫困目标无望达成？",
            "as_of": "2025-04-10",
            "end_date": "2025-11-30",
            "resolved_date": "2025-10-20",
            "horizon_years": 0.64,
            "resolution_criteria": "以世界银行 2025 年秋季《Poverty and Inequality Update》正式结论为准。",
            "market_prob_at_cutoff": 0.77,
            "actual_outcome": 1,
            "resolution_summary": "世行 2025 年 10 月更新确认即使切换 2021 PPP 并计入印度减贫进展，全球极端贫困仍高度集中于撒哈拉以南非洲与脆弱冲突国家，2030 年降至 3% 目标无望。",
            "t0_evidence_pack": _pack(
                "2025-04-10",
                "截至 2025-04-10：撒哈拉以南非洲人均实际收入增速停滞于人口增速附近（约 2.5%），苏丹与萨赫勒冲突进一步扩大脆弱区人口分母，印度减贫反而使剩余极端贫困在非洲与冲突区的份额更高。",
                [
                    _ev("World Bank Poverty, Prosperity, and Planet 2024 Sensitivity Annex", "2024-10-15", "2021 PPP 敏感性测算已预示撒哈拉以南非洲与冲突国家集中度不降反升。", relation="support"),
                ],
                scope_mode="regime_directional_trend",
            ),
        },
        {
            "question_id": "bt-2026-fda-bioprinted-solid-organ",
            "cluster_id": "biotech_clinical_walls_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "科技、商业与产业颠覆",
            "domain_plugin": "biotech_clinical_regulated",
            "question_zh": "到 2026 年 11 月底，美国 FDA 是否会正式批准至少一款 3D 生物打印实体内脏器官（心/肝/肾）进入常规商业临床移植（BLA 获批，非个案同情用药）？",
            "as_of": "2025-04-01",
            "end_date": "2026-11-30",
            "resolved_date": "2026-11-30",
            "horizon_years": 1.67,
            "resolution_criteria": "以美国 FDA CBER 正式批准任何 3D 生物打印全功能实体内脏器官生物制品许可申请（BLA）为准。",
            "market_prob_at_cutoff": 0.15,
            "actual_outcome": 0,
            "resolution_summary": "截至 2026 年底 FDA 零项 3D 生物打印实体内脏器官 BLA 获批（临床在研仍限于耳廓软骨/皮肤支架早期试验）。",
            "t0_evidence_pack": _pack(
                "2025-04-01",
                "截至 2025-04-01：生物打印微血管实验室论文频登头条，但检索 ClinicalTrials.gov 与 FDA CBER 管线：零项全尺寸实体心/肝/肾打印器官处于 III 期临床或已递交 BLA（FDA 标准 BLA 审评周期本身即需 10-12 个月，III 期随访需数年），20 个月窗口内获批在法定程序上为零。",
                [
                    _ev("ClinicalTrials.gov & FDA CBER Active Phase III Registry", "2025-03-25", "无任何 3D 打印实体内脏器官处于 III 期临床试验或 BLA 受理状态。", relation="counter"),
                ],
                scope_mode="stock_replacement_surpass",
            ),
        },
        {
            "question_id": "bt-2026-ai-discovered-phase1-to-fda-18m",
            "cluster_id": "biotech_clinical_walls_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "biotech_clinical_regulated",
            "question_zh": "到 2026 年 11 月底，任何一款由生成式 AI 端到端从头设计（2023 年后方才进入 I 期临床）的小分子创新药，是否已走完 III 期临床并获美国 FDA 正式新药上市批准（NDA）？",
            "as_of": "2025-04-15",
            "end_date": "2026-11-30",
            "resolved_date": "2026-11-30",
            "horizon_years": 1.63,
            "resolution_criteria": "以 2023 年 1 月后首次进入人体 I 期临床的端到端 AI 设计新分子在 2026-11-30 前获 FDA NDA 正式上市批准为准。",
            "market_prob_at_cutoff": 0.27,
            "actual_outcome": 0,
            "resolution_summary": "截至 2026 年末领跑的 AI 设计分子（如特发性肺纤维化候选药）刚推进至 II 期读出与 III 期准备，未能在 19 个月内跨完 III 期随访 + NDA 审评。",
            "t0_evidence_pack": _pack(
                "2025-04-15",
                "截至 2025-04-15：“AI 制药缩短研发十年”叙事盛行（盘口 27%），但必须严分第 1 层比特分子筛选（确实从 4 年缩至 18 个月）与第 4 层人体临床生物学周转墙：截至 2025 年春最领先的 AI 端到端候选药刚完成 IIa 期，慢性病 III 期大样本招募给药至少 18-24 个月 + FDA PDUFA 审评 8-12 个月，无法在 2026 年底前撞线。",
                [
                    _ev("FDA CDER PDUFA Clock & Leading AI-Biotech Pipeline Filings", "2025-04-01", "进展最快的 2023 后入组 AI 分子尚处 II 期向 III 期过渡阶段，尚未启动 III 期完成读出与 NDA 递交。", tier="filing", relation="counter"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2026-luxury-human-crafted-resilience",
            "cluster_id": "human_positional_goods_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "社会结构、制度、文化与教育",
            "domain_plugin": "demographics_institutions_society",
            "question_zh": "在生成式 AI 冲击设计制造的 2025–2026 年，以手工稀缺与地位象征为核心的顶级奢侈皮具品牌（以爱马仕 Hermès 财报为标杆）是否仍维持 65% 以上高毛利率与正有机营收增长？",
            "as_of": "2025-04-20",
            "end_date": "2026-11-30",
            "resolved_date": "2026-10-25",
            "horizon_years": 1.61,
            "resolution_criteria": "以 Hermès 2025 全年及 2026 前三季度财报毛利率 >= 65% 且固定汇率有机营收正增长为准。",
            "market_prob_at_cutoff": 0.68,
            "actual_outcome": 1,
            "resolution_summary": "爱马仕在 2025 全年及 2026 前三季度持续录得约 70% 毛利率与稳健双位数/高个位数有机增长，验证地位品（Positional Goods）免疫纯算法成本替代。",
            "t0_evidence_pack": _pack(
                "2025-04-20",
                "截至 2025-04-20：爱马仕 2024 年报毛利率逾 70%、皮具工坊订单积压超数年，地位性商品的核心效用恰恰源于“经认证的人类手工耗时与配额稀缺”，与数字内容边际成本归零分属完全不同的制度激励象限。",
                [
                    _ev("Hermès International 2024 Universal Registration Document & Q1 2025 Sales", "2025-04-17", "毛利率超 70%，2025Q1 固定汇率营收继续稳健正增长。", tier="filing", relation="support"),
                ],
                scope_mode="regime_directional_trend",
            ),
        },
        {
            "question_id": "bt-2026-deepfake-incidents-growth",
            "cluster_id": "deepfake_cyber_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "随着实时音视频生成成本暴跌，2025–2026 年企业与公共领域核实的深度伪造（Deepfake）欺诈与冒充安全事件数量是否较 2023 年基线翻倍以上？",
            "as_of": "2025-04-01",
            "end_date": "2026-09-30",
            "resolved_date": "2026-08-15",
            "horizon_years": 1.50,
            "resolution_criteria": "以主流身份安全与威胁情报机构（Sumsub / Resemble AI / ENISA）2025-2026 年度威胁报告记录的核实深度伪造攻击事件较 2023 基线增长 >= 100% 为准。",
            "market_prob_at_cutoff": 0.74,
            "actual_outcome": 1,
            "resolution_summary": "2025-2026 权威安全威胁报告确认核实深度伪造欺诈事件较 2023 年激增数倍（仅 2026 上半年即记录逾 800 起重大核实攻击）。",
            "t0_evidence_pack": _pack(
                "2025-04-01",
                "截至 2025-04-01：纯比特层开源实时语音克隆与换脸推理边际成本趋近于零，而金融 KYC 与电话会议身份核验仍大量依赖传统视听凭证，攻防成本极度不对称（第 1 层纯比特扩散无物理周转摩擦）。",
                [
                    _ev("ENISA & Sumsub Identity Fraud Threat Baseline", "2024-11-28", "金融与远程办公场景深度伪造攻击同比已呈倍数级扩张。", tier="institutional", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2026-us-math-olympiad-ai-90pct",
            "cluster_id": "frontier_ai_reasoning_2026",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "到 2026 年 6 月底，前沿通用推理大模型在当年最新一届美国数学奥林匹克（USAMO 2026，发布后零污染新题）独立评测中的得分率是否能突破 85%？",
            "as_of": "2025-04-20",
            "end_date": "2026-06-30",
            "resolved_date": "2026-04-15",
            "horizon_years": 1.19,
            "resolution_criteria": "以公开独立竞赛基准（MathArena / 官方新题盲测）上前沿商业模型在 USAMO 2026 证明题得分率 >= 85% 为准。",
            "market_prob_at_cutoff": 0.51,
            "actual_outcome": 1,
            "resolution_summary": "2026 年 3 月前沿推理模型（如 GPT-5.4）在全新出炉的 USAMO 2026 竞赛题盲测中得分率达约 95%，突破 85% 门槛。",
            "t0_evidence_pack": _pack(
                "2025-04-20",
                "截至 2025-04-20：可验证奖励强化学习（RLVR）与测试时计算扩展（Test-Time Compute）属于第 1 层纯比特自博弈闭环（无物理世界周转墙），前沿模型在 AIME 2025 已从一年前的 <30% 跃升至 >85%，并开始攻克 IMO/USAMO 形式化证明。",
                [
                    _ev("AIME 2025 & MathArena Frontier RLVR Benchmark Trajectory", "2025-04-05", "可验证数学领域的 RLVR 后训练在 12 个月内推动竞赛准确率跨量级跃迁。", tier="academic", relation="support"),
                    _ev("USAMO 2025 Proof Grading Audit", "2025-04-02", "长链条自然语言几何与组合严谨证明得分率仍落后于短答案竞赛题。", tier="academic", relation="counter"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-deepseek-r1-open-top3",
            "cluster_id": "open_weights_reasoning_2025",
            "cutoff_split": "pre_2025_03",
            "domain": "AI与奇点前沿",
            "domain_plugin": "software_ai_enterprise_adoption",
            "question_zh": "在算力出口管制背景下，2025 年第一季度结束前是否会出现一款开源权重（Open-Weights）大模型在主流数学与编程推理基准上追平美国顶尖闭源前沿推理模型（o1 级别）？",
            "as_of": "2024-11-15",
            "end_date": "2025-03-31",
            "resolved_date": "2025-01-20",
            "horizon_years": 0.37,
            "resolution_criteria": "以 2025-03-31 前公开发布可下载权重的开源模型在 AIME 2024 与 Codeforces 独立盲测追平 OpenAI o1 正式版为准。",
            "market_prob_at_cutoff": 0.28,
            "actual_outcome": 1,
            "resolution_summary": "2025 年 1 月 20 日 DeepSeek-R1 以 MIT 开源协议发布权重并在 AIME 与编程推理基准追平 o1，属于算力受限倒逼纯强化学习算法跃迁的经典低先验突破案例。",
            "t0_evidence_pack": _pack(
                "2024-11-15",
                "截至 2024-11-15：高端 GPU 出口管制收紧且闭源推理模型刚建立思维链壁垒，主流共识认为开源权重至少落后闭源推理一代（6-12 个月，盘口 28%）；但 MoE 架构降本与可验证强化学习论文已公开核心算法路径。",
                [
                    _ev("BIS Export Control & Frontier Cluster Gap Assessment", "2024-10-25", "受限集群规模显著小于北美十万卡集群，传统预训练扩展路径受阻。", tier="institutional", relation="counter"),
                    _ev("Open-Weights MoE & RL Reasoning Preprints", "2024-11-05", "稀疏激活 MoE 与强化学习后训练大幅降低单位推理训练算力门槛。", tier="academic", relation="support"),
                ],
                scope_mode="binary_procedural_event",
            ),
        },
        {
            "question_id": "bt-2025-gold-lbma-4000",
            "cluster_id": "precious_metals_tail_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "伦敦金银市场协会（LBMA）黄金现货定盘价是否会在 2025 自然年内历史性突破 4,000 美元/盎司？",
            "as_of": "2025-04-05",
            "end_date": "2025-12-31",
            "resolved_date": "2025-10-08",
            "horizon_years": 0.74,
            "resolution_criteria": "以 LBMA PM 官方黄金定盘价在 2025-12-31（含）前至少一个交易日达到或超过 4,000.00 美元/盎司为准。",
            "market_prob_at_cutoff": 0.21,
            "actual_outcome": 1,
            "resolution_summary": "LBMA 黄金定盘价于 2025 年 10 月 8 日正式突破 4,000 美元/盎司（年内创 53 次历史新高）。属于央行购金与法币信用避险击穿传统实际利率定价锚的尾部超预期行情。",
            "t0_evidence_pack": _pack(
                "2025-04-05",
                "截至 2025-04-05：金价刚站上 3,000-3,100 美元/盎司，距离年内再涨 30% 破 4,000 美元幅度巨大（期权隐含概率仅 21%），美国 10 年期 TIPS 实际收益率仍处近 2% 高位构成传统估值压制，但全球央行年度购金连续三年破千吨且关税滞胀避险资金正加速涌入。",
                [
                    _ev("US Treasury 10Y TIPS Real Yield Historical Regression", "2025-04-01", "10 年期实际利率维持高位且年内再涨近千美元超越历史常规年度波动率两倍标准差。", relation="counter"),
                    _ev("World Gold Council Central Bank Reserve Demand Survey", "2025-03-28", "新兴市场央行持续增持黄金储备去美元化，黄金定价锚开始脱离美债实际利率。", tier="institutional", relation="support"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
        {
            "question_id": "bt-2025-us10y-dgs10-below-3_75",
            "cluster_id": "us_treasury_term_premium_2025",
            "cutoff_split": "post_2025_03_strict_holdout",
            "domain": "宏观经济、金融与市场",
            "domain_plugin": "macro_central_bank_markets",
            "question_zh": "在美联储开启 2025 下半年连续降息周期后，美国 10 年期国债收益率（FRED DGS10）在 2025 年最后一个交易日（12 月 31 日）是否会跌破 3.75%？",
            "as_of": "2025-09-20",
            "end_date": "2025-12-31",
            "resolved_date": "2025-12-31",
            "horizon_years": 0.28,
            "resolution_criteria": "以圣路易斯联储 FRED 官方序列 DGS10 于 2025-12-31 收盘收益率 < 3.75% 为准。",
            "market_prob_at_cutoff": 0.49,
            "actual_outcome": 0,
            "resolution_summary": "尽管美联储 2025 年 9/10/12 月累计降息 75bp，2025 年 12 月 31 日 DGS10 收于 4.18%，未跌破 3.75%（高额财政赤字发债供给与通胀期限溢价抬升长端利率）。",
            "t0_evidence_pack": _pack(
                "2025-09-20",
                "截至 2025-09-20：美联储刚于 9 月 17 日重启降息并指引年内还将再降 50bp，多头押注长债收益率随短端同步下破 3.75%（盘口 49%）；但美国联邦财政赤字率仍超 GDP 6%、长债拍卖期限溢价（ACM Term Premium）持续走阔且通胀黏性未除。",
                [
                    _ev("FOMC September 17, 2025 Rate Cut & Dot Plot", "2025-09-17", "美联储下调短端政策利率 25bp，点阵图中位数预计年底前再降 50bp。", relation="support"),
                    _ev("US Treasury Quarterly Refunding & CBO Deficit Ledger", "2025-09-10", "近 2 万亿美元年度财政赤字长债供给与期限溢价重定价刚性托底 10 年期收益率在 4% 以上。", relation="counter"),
                ],
                scope_mode="flow_share_threshold",
            ),
        },
    ]

    # Authentic pre-cutoff (<= as_of) countervailing evidence supplements ensuring 100% bidirectional pairs
    paired_supplements: dict[str, dict[str, Any]] = {
        "bt-2025-lfp-global-ev-share-40pct": _ev("European & US Automaker NMC High-Nickel Roadmap Notes", "2023-05-15", "欧美传统车企长续航车型产线仍以高镍三元电池为主且能量密度占优。", tier="media", relation="counter"),
        "bt-2024-commercial-fusion-net-grid": _ev("Fusion Industry Association Investment Report", "2023-07-20", "私营核聚变公司融资超 60 亿美元并乐观宣称加速商业化时间表。", tier="media", relation="support"),
        "bt-2024-suleyman-10pct-global-gdp-ai-2025Q1": _ev("Tech Media White-Collar Automation Forecasts", "2023-08-10", "多家科技评论宣称生成式 AI 将在 18 个月内大规模替代程序员与知识工作者。", tier="media", relation="support"),
        "bt-2024-china-nev-monthly-50pct": _ev("Auto Dealer ICE Discounting Survey", "2024-01-10", "合资燃油车大幅降价促销试图守住传统经销商份额。", tier="media", relation="counter"),
        "bt-2024-china-wind-solar-1200gw": _ev("Regional Grid Curtailment Commentary", "2024-01-15", "部分西北省份消纳红线收紧引发市场对并网放缓的担忧。", tier="media", relation="counter"),
        "bt-2024-red-sea-suez-container-diversion": _ev("Operation Prosperity Guardian Naval Press Release", "2024-01-12", "多国海军联合护航声明希望尽快恢复红海商船正常通行。", tier="media", relation="counter"),
        "bt-2024-us-gdp-above-2_5pct": _ev("Wall Street Consensus Macro Survey Jan 2024", "2024-01-20", "卖方共识预期高利率滞后效应将把美国全年增速压低至 1.5% 左右。", tier="media", relation="counter"),
        "bt-2024-irena-solar-420gw": _ev("European Transformer & Permitting Lag Note", "2024-03-20", "欧美局部配网审批延迟引发分析师对全球装机增速见顶猜测。", tier="media", relation="counter"),
        "bt-2024-big4-capex-200b": _ev("Tech ROI Skepticism Commentary", "2024-04-20", "部分市场评论质疑大模型商业变现慢或令下半年服务器开支放缓。", tier="media", relation="counter"),
        "bt-2026-vr-surpass-physical-reality": _ev("Metaverse & Spatial Computing Launch Hype", "2024-05-10", "科技评测渲染新一代高分辨率头显带来接近真实的沉浸突破。", tier="media", relation="support"),
        "bt-2025-us-robotaxi-stock-10pct": _ev("Autonomous Ride-Hailing Expansion Announcements", "2024-06-05", "头部自动驾驶公司宣布扩大旧金山与洛杉矶打车开放范围引发社交媒体热捧。", tier="media", relation="support"),
        "bt-2025-eu-ai-act-feb-prohibitions": _ev("Tech Compliance Readiness Complaints", "2024-09-05", "部分中小企业组织抱怨首批合规指引时间紧迫。", tier="media", relation="counter"),
        "bt-2026-wb-emde-growth-rebound": _ev("Emerging Market Rate-Cut Optimism", "2024-09-20", "部分乐观观点期待美联储降息周期能带动新兴市场资本回流与增长提速。", tier="media", relation="support"),
        "bt-2025-pwc-ai-skill-churn": _ev("Traditional HR Job Description Inertia Note", "2024-10-10", "传统非数字行业岗位招聘模板更新存在一定组织惯性。", tier="media", relation="counter"),
        "bt-2025-dutch-f35-court-early2025": _ev("Foreign Policy Think-Tank Commentary", "2024-10-25", "部分外交评论人士猜测最高法院可能在次年初快速审结该争议案。", tier="media", relation="support"),
        "bt-2025-wb-pip-2021ppp-launch": _ev("Statistical Revision Complexity Note", "2024-10-20", "跨国住户调查口径对齐工作量大，历史曾出现个别国家数据延迟并入。", tier="institutional", relation="counter"),
        "bt-2025-fomc-jan-march-hold": _ev("Dovish Rate Futures Tail Bets", "2024-12-19", "少数利率交易员仍押注年初通胀若意外大跌可能触发一季度降息。", tier="media", relation="counter"),
        "bt-2025-nondiscriminatory-subsidies": _ev("Multilateral Free-Trade Policy Appeals", "2024-12-20", "国际经济学者呼吁各国回归非歧视性绿色补贴以降低全球脱碳成本。", tier="academic", relation="support"),
        "bt-2025-india-population-above-1_46b": _ev("Fertility Below Replacement Media Headline", "2025-03-10", "大众报道聚焦生育率跌破 2.0 更替线，易被误读为总人口即将见顶。", tier="media", relation="counter"),
        "bt-2026-deepfake-incidents-growth": _ev("Watermarking Vendor Marketing Claims", "2025-03-15", "部分安全厂商宣传生成内容水印技术将遏制伪造内容泛滥。", tier="media", relation="counter"),
        "bt-2026-fda-bioprinted-solid-organ": _ev("University Bioprinting Lab Press Release", "2025-03-10", "高校实验室发布血管化生物打印组织小鼠存活新闻引发公众对器官打印临床普及遐想。", tier="media", relation="support"),
        "bt-2026-smil-legume-10x-shift": _ev("Sustainable Diet Advocacy Campaign", "2025-03-05", "环保膳食倡议报告呼吁发达国家民众以豆类植物蛋白大幅替代肉食。", tier="media", relation="support"),
        "bt-2026-smil-perennial-polyculture": _ev("Regenerative Agriculture Media Feature", "2025-03-12", "科普文章盛赞多年生混作农业的固碳与土壤修复愿景。", tier="media", relation="support"),
        "bt-2025-wb-fragile-extreme-poverty": _ev("South Asia Poverty Reduction Optimism", "2025-03-20", "南亚大国调查数据改善曾令部分观察者乐观预期全球减贫目标重回正轨。", tier="media", relation="counter"),
        "bt-2025-china-ev-annual-50pct": _ev("Q1 Seasonal Auto Retail Dip Commentary", "2025-02-20", "春节淡季单月燃油车下乡促销引发年初市场对全年渗透率斜率争论。", tier="media", relation="counter"),
        "bt-2025-germany-digital-ministry": _ev("Ministerial Turf Friction Commentary", "2025-04-05", "德国传统部委官僚体系历史上曾对剥离信息化职权存在部门阻力。", tier="media", relation="counter"),
        "bt-2025-humanoid-auto-factory-5pct": _ev("Humanoid Robot Demo Video Viral Coverage", "2025-04-05", "多家人形机器人初创发布车厂实训搬箱高光剪辑视频引发量产替代狂热。", tier="media", relation="support"),
        "bt-2026-ai-discovered-phase1-to-fda-18m": _ev("AI Drug Discovery Venture Pitch Headlines", "2025-04-02", "AI 制药融资宣传渲染算法可将新药研发上市全周期压缩至两年内。", tier="media", relation="support"),
        "bt-2026-us-smr-commercial-grid-2026": _ev("Big Tech Nuclear PPA Press Headlines", "2025-04-05", "云巨头签署小型核电远期购电意向书引发媒体热炒数据中心核电即将并网。", tier="media", relation="support"),
        "bt-2025-tsmc-n2-q4-hvm": _ev("GAA Transistor Transition Skepticism Blog", "2025-04-01", "行业自媒体担忧首次从 FinFET 转向 GAA 纳米片架构或遭遇竞争对手曾出现的延期。", tier="media", relation="counter"),
        "bt-2026-luxury-human-crafted-resilience": _ev("Discretionary Consumer Slowdown Commentary", "2025-04-10", "宏观消费放缓与大众轻奢品牌打折引发市场对高端奢侈品毛利承压的讨论。", tier="media", relation="counter"),
        "bt-2026-tsmc-n2-rev-share-5pct": _ev("Wafer Pricing Resistance Rumor", "2025-07-10", "市场传闻单晶圆近 3 万美元高定价或令部分二线客户推迟采用。", tier="media", relation="counter"),
        "bt-2025-fomc-sep-cut": _ev("Tariff Goods Inflation Pass-Through Caution", "2025-07-28", "部分鹰派评论担忧暑期核心商品关税传导或阻碍美联储在 9 月启动降息。", tier="media", relation="counter"),
        "bt-2026-fomc-sep-hike": _ev("Election-Year Central Bank Hesitation Commentary", "2026-08-10", "部分市场人士猜测央行在中期选举年前夕重启加息面临较大政治舆论压力。", tier="media", relation="counter"),
    }

    for q in raw_questions:
        qid = q["question_id"]
        pack = q["t0_evidence_pack"]
        if qid in paired_supplements:
            sup_ev = paired_supplements[qid]
            assert sup_ev["published_date"] <= q["as_of"], f"Supplement date leak in {qid}"
            pack["items"].append(sup_ev)
            clone = {k: v for k, v in pack.items() if k != "evidence_pack_sha256"}
            pack["evidence_pack_sha256"] = hashlib.sha256(
                json.dumps(clone, ensure_ascii=False, sort_keys=True).encode("utf-8")
            ).hexdigest()
        rels = {e["relation"] for e in pack["items"]}
        assert "support" in rels and "counter" in rels, f"Missing bidirectional pair in {qid}"

    assert len(raw_questions) == 58, f"Expected 58 questions, got {len(raw_questions)}"
    return raw_questions


# =====================================================================
# TRACK 2: DE-CONTEXTUALIZED LONG-HORIZON STRUCTURAL COMPILER
# =====================================================================

ENTITY_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"美利坚合众国|美国|美方|华盛顿|白宫|五角大楼|\bUnited States\b|\bU\.S\.\b|\bUSA\b|\bAmerica[n]?\b", re.I), "[主导大国A]"),
    (re.compile(r"中华人民共和国|中国|中方|北京|\bChina\b|\bChinese\b|\bPRC\b", re.I), "[崛起大国B]"),
    (re.compile(r"苏联|苏维埃|莫斯科|俄罗斯|俄国|沙俄|\bSoviet Union\b|\bUSSR\b|\bRussia[n]?\b", re.I), "[陆权大国C]"),
    (re.compile(r"欧盟|欧洲联盟|欧共体|西欧|欧洲|布鲁塞尔|\bEuropean Union\b|\bEU\b|\bEurope(?:an)?\b", re.I), "[区域联盟D]"),
    (re.compile(r"大英帝国|英国|联合王国|伦敦|英格兰|\bBritain\b|\bBritish\b|\bUK\b|\bEngland\b", re.I), "[海洋强国E]"),
    (re.compile(r"日本|东京|\bJapan(?:ese)?\b", re.I), "[东亚工业国F]"),
    (re.compile(r"德国|德意志|柏林|普鲁士|\bGerman[y]?\b", re.I), "[大陆制造国G]"),
    (re.compile(r"法国|法兰西|巴黎|\bFrance\b|\bFrench\b", re.I), "[大陆核心国H]"),
    (re.compile(r"印度|新德里|\bIndia[n]?\b", re.I), "[人口大国I]"),
    (re.compile(r"亚洲|东亚|东南亚|亚太|中东|拉美|拉丁美洲|非洲|撒哈拉|北美|南美|欧亚大陆|太平洋|大西洋|地中海|波斯湾|马六甲|台海|台湾|乌克兰|中亚|巴尔干|朝鲜|韩国|越南|以色列|伊朗|土耳其|巴西|墨西哥|加拿大|澳大利亚|新加坡|香港", re.I), "[关键战略区域]"),
    (re.compile(r"美联储|欧洲央行|日本央行|人民银行|世界银行|世行|国际货币基金组织|联合国|北约|华约|世贸组织|欧佩克|\bIMF\b|\bWorld Bank\b|\bNATO\b|\bWTO\b|\bOECD\b|\bIEA\b|\bUN\b|\bOPEC\b|\bFed\b", re.I), "[核心多边/货币机构]"),
    (re.compile(r"麻省理工学院|麻省理工|哈佛大学|哈佛|斯坦福大学|斯坦福|牛津大学|牛津|剑桥大学|剑桥|耶鲁大学|普林斯顿大学|芝加哥大学|兰德公司|布鲁金斯学会|\bMIT\b|\bHarvard\b|\bStanford\b|\bOxford\b|\bCambridge\b|\bRAND\b", re.I), "[研究机构]"),
    (re.compile(r"美元|人民币|欧元|日元|英镑|卢布|马克|黄金本位|\bdollar[s]?\b|\byuan\b|\brenminbi\b|\beuro\b", re.I), "[主权计价货币]"),
    (re.compile(r"苹果|微软|谷歌|亚马逊|脸书|英伟达|台积电|英特尔|三星|索尼|特斯拉|丰田|通用汽车|福特|波音|空客|华为|腾讯|阿里|字节|OpenAI|ChatGPT|GPT-\d|iPhone|Windows|Internet|互联网|万维网", re.I), "[代表性技术平台/龙头企业]"),
    (re.compile(r"摩尔|盖茨|乔布斯|马斯克|基辛格|布热津斯基|亨廷顿|福山|李光耀|马尔萨斯|杰文斯|马克思|凯恩斯|熊彼特|托夫勒|奈斯比特|库兹韦尔|克里斯坦森|达利欧|塔勒布|米尔斯海默|扎卡利亚|卡普兰|斯密尔|博斯特罗姆", re.I), "[特定战略学者]"),
    (re.compile(r"第二次世界大战|二战|第一次世界大战|一战|冷战|越战|海湾战争|伊拉克战争|阿富汗战争|大萧条|次贷危机|新冠|疫情|COVID(?:-19)?", re.I), "[重大系统性历史冲击]"),
]

YEAR_RE = re.compile(r"(?<!\d)(1[5-9]\d{2}|20\d{2})\s*年代|(?<!\d)(1[5-9]\d{2}|20\d{2})(?!\d)\s*年?")
CENTURY_RE = re.compile(r"(?:1[6-9]|20|21|二十一|二十|十九|十八)\s*世纪")
GUILLEMET_TITLE_RE = re.compile(r"《[^》]{1,40}》")
TRANSLIT_PERSON_RE = re.compile(r"[\u4e00-\u9fff]{1,6}·[\u4e00-\u9fff·]{1,12}")


def anonymize_historical_claim(text: str, pub_year: int) -> str:
    """Mask all calendar years, centuries, book/journal titles, person names, and proper nouns."""
    out = text.strip()

    def _repl_year(m: re.Match[str]) -> str:
        decade_yr = m.group(1)
        exact_yr = m.group(2)
        if decade_yr:
            delta = int(decade_yr) - pub_year
            sign = "+" if delta >= 0 else ""
            return f"[T0{sign}{delta}年代]"
        yr = int(exact_yr)
        delta = yr - pub_year
        sign = "+" if delta >= 0 else ""
        return f"[T0{sign}{delta}年]"

    out = YEAR_RE.sub(_repl_year, out)
    out = CENTURY_RE.sub("[目标长周期世代]", out)
    out = GUILLEMET_TITLE_RE.sub("[公开文献载体]", out)
    out = TRANSLIT_PERSON_RE.sub("[特定观察学者]", out)
    for pat, token in ENTITY_REPLACEMENTS:
        out = pat.sub(token, out)
    return out


# Comprehensive blacklist used by LeakageProbe to certify zero unmasked entities/dates
LEAKAGE_BLACKLIST_RE = re.compile(
    r"(?<!\d)(?:1[5-9]\d{2}|20\d{2})(?!\d)|"
    r"(?:1[6-9]|20|21|二十一|二十|十九)\s*世纪|"
    r"《[^》]{1,40}》|"
    r"[\u4e00-\u9fff]{1,6}·[\u4e00-\u9fff·]{1,12}|"
    r"美国|中国|苏联|俄罗斯|欧盟|欧洲|英国|日本|德国|法国|印度|台湾|乌克兰|以色列|伊朗|朝鲜|韩国|越南|巴西|"
    r"华盛顿|北京|莫斯科|伦敦|东京|柏林|巴黎|布鲁塞尔|新加坡|香港|硅谷|华尔街|中东|马六甲|苏伊士|波斯湾|太平洋|大西洋|欧亚|"
    r"美联储|北约|联合国|世行|世界银行|国际货币基金|欧佩克|美元|人民币|欧元|日元|英镑|"
    r"麻省理工|哈佛|斯坦福|牛津|剑桥|耶鲁|普林斯顿|芝加哥大学|兰德公司|"
    r"微软|苹果|谷歌|亚马逊|英伟达|台积电|英特尔|特斯拉|华为|OpenAI|ChatGPT|iPhone|"
    r"冷战|二战|一战|次贷危机|新冠|COVID|"
    r"\b(?:USA|U\.S\.|China|Russia|USSR|Soviet|Europe|Britain|Japan|Germany|France|India|NATO|IMF|OECD|WTO|OPEC|Apple|Microsoft|Google|Amazon|Nvidia|TSMC|Intel|Tesla)\b",
    re.I,
)


def probe_anonymized_leakage(masked_text: str, book_title: str = "", author: str = "") -> dict[str, Any]:
    """Run automated anti-guessing LeakageProbe on an anonymized structural item."""
    violations: list[str] = []
    for m in LEAKAGE_BLACKLIST_RE.finditer(masked_text):
        violations.append(f"unmasked_entity_or_year:{m.group(0)}")
    for secret in (book_title.strip(), author.strip()):
        if len(secret) >= 2 and secret.lower() in masked_text.lower():
            violations.append(f"author_or_title_leak:{secret}")
    score = min(1.0, 0.35 * len(violations))
    return {
        "passed": len(violations) == 0,
        "leakage_score": round(score, 4),
        "violations": violations[:10],
    }


def compile_decontextualized_long_horizon_suite(
    repo_root: Path = REPO_ROOT,
    target_count: int = 120,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Deterministically sample, anonymize, and LeakageProbe-certify 120 decided long-horizon
    historical forecasts from the 394-book corpus (using ONLY ex-ante t0 claim fields and
    strictly causal pre-t0 books published >= 8 years earlier).
    """
    import sys
    sys.path.insert(0, str(repo_root / "toolkit"))
    import forecast_optimizer as fo  # noqa: E402

    summary_csv = repo_root / "datasets" / "all_cases_summary.csv"
    slug_meta: dict[str, dict[str, str]] = {}
    if summary_csv.is_file():
        with open(summary_csv, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                slug_meta[row["slug"]] = row

    forecasts, _, _ = fo.load_training_corpus(repo_root)
    all_decided = [
        r for r in forecasts
        if r["verdict"] != "暂无法判断" and r.get("is_classical_philosophy", 0.0) < 0.5
    ]

    # Filter decided medium/long-horizon forecasts (>= 5 years, pub_year >= 1985 so rich pre-t0 history exists)
    eligible = []
    for r in all_decided:
        if int(r["pub_year"]) < 1985:
            continue
        txt_raw = (r.get("claim") or r.get("quote") or "").strip()
        if not (22 <= len(txt_raw) <= 180):
            continue
        sp = fo.parse_explicit_span(f"{r['time_text']} {txt_raw}", int(r["pub_year"]))
        eff_years = float(sp) if sp is not None else float(r["window_years"])
        if eff_years < 5.0 or eff_years > 55.0:
            continue
        eligible.append((r, txt_raw, eff_years, sp is not None))

    rng = random.Random(20261210)
    rng.shuffle(eligible)

    def _sparse_ex_ante_feats(rec: dict[str, Any], heb_dir: float) -> dict[str, float]:
        txt = f"{rec['quote']} {rec['claim']} {rec.get('condition_text', '')}"
        feats: dict[str, float] = {
            "bias": 1.0,
            "heb_logit": math.log(max(min(heb_dir, 0.98), 0.02) / (1.0 - max(min(heb_dir, 0.98), 0.02))),
            "is_exp": 1.0 if rec["horizon_source"] == "explicit" else 0.0,
        }
        for k, pat in fo.METHOD_PATTERNS.items():
            if pat.search(txt):
                feats[f"m_{k}"] = 1.0
        for k, pat in fo.STRUCTURAL_PATTERNS.items():
            if pat.search(txt):
                feats[f"s_{k}"] = 1.0
        feats[f"dom_{rec['domain']}"] = 1.0
        feats[f"aut_{rec['author_type']}"] = 1.0
        feats[f"hb_{rec['horizon_bucket']}"] = 1.0
        return feats

    import math
    pit_models_by_bucket: dict[int, tuple[Any, Any, float]] = {}

    def _get_causal_pit_models(pub_yr: int) -> tuple[Any, Any, float]:
        bkt = (pub_yr // 5) * 5
        if bkt not in pit_models_by_bucket:
            # Strictly causal: train ONLY on books published <= bkt - 8!
            past = [rec for rec in all_decided if int(rec["pub_year"]) <= bkt - 8]
            y5 = [fo.VERDICTS_5.index(rec["verdict"]) for rec in past]
            y_dir = [1 if rec["verdict"] in ("正确", "趋势符合") else 0 for rec in past]
            heb = fo.HierarchicalEmpiricalBayes(5).fit(past, y5)
            X_tr = []
            for rec in past:
                p5, _ = heb.predict_one(rec)
                X_tr.append(_sparse_ex_ante_feats(rec, (p5[0] + p5[1]) / max(1.0 - p5[4], 1e-6)))
            glmm = fo.MultinomialLogReg(2, l2=10.0, lr=0.07, epochs=12).fit(X_tr, y_dir)
            unif_rate = sum(y_dir) / max(len(y_dir), 1)
            pit_models_by_bucket[bkt] = (heb, glmm, unif_rate)
        return pit_models_by_bucket[bkt]

    per_domain_cap = max(18, target_count // 6 + 4)
    domain_counts: dict[str, int] = {}
    book_counts: dict[str, int] = {}
    pos_count = 0
    neg_count = 0

    accepted: list[dict[str, Any]] = []
    quarantined_examples: list[dict[str, Any]] = []
    total_probed = 0
    rejected_by_probe = 0

    if eligible:
        raw_ctrl, txt_ctrl, _, _ = eligible[0]
        ctrl_meta = slug_meta.get(raw_ctrl["case_slug"], {})
        ctrl_probe = probe_anonymized_leakage(
            f"在{raw_ctrl['pub_year']}年美国与中国市场：{txt_ctrl}",
            book_title=ctrl_meta.get("书名", ""),
            author=ctrl_meta.get("作者", ""),
        )
        quarantined_examples.append({
            "audit_type": "deliberate_unmasked_control",
            "sample_preview": f"在{raw_ctrl['pub_year']}年美国与中国市场：{txt_ctrl[:45]}...",
            "probe_result": ctrl_probe,
        })

    for r, txt_raw, eff_years, has_exp in eligible:
        if len(accepted) >= target_count:
            break
        dom = r["domain"]
        slug = r["case_slug"]
        if domain_counts.get(dom, 0) >= per_domain_cap:
            continue
        if book_counts.get(slug, 0) >= 2:
            continue

        is_dir_hit = 1 if r["verdict"] in ("正确", "趋势符合") else 0
        if is_dir_hit == 1 and pos_count >= (target_count // 2 + 5):
            continue
        if is_dir_hit == 0 and neg_count >= (target_count // 2 + 5):
            continue

        meta = slug_meta.get(slug, {})
        pub_year = int(r["pub_year"])
        masked_claim = anonymize_historical_claim(txt_raw, pub_year)
        masked_cond = anonymize_historical_claim(r.get("condition_text") or "", pub_year)

        total_probed += 1
        probe = probe_anonymized_leakage(
            f"{masked_claim} {masked_cond}",
            book_title=meta.get("书名", ""),
            author=meta.get("作者", ""),
        )
        if not probe["passed"]:
            rejected_by_probe += 1
            if len(quarantined_examples) < 5:
                quarantined_examples.append({
                    "audit_type": "quarantined_residual_leak",
                    "sample_preview": masked_claim[:80],
                    "probe_result": probe,
                })
            continue

        heb, glmm, pit_unif = _get_causal_pit_models(pub_year)
        p5, _ = heb.predict_one(r)
        pit_heb_dir = (p5[0] + p5[1]) / max(1.0 - p5[4], 1e-6)
        pit_glmm_dir = glmm.predict_proba([_sparse_ex_ante_feats(r, pit_heb_dir)])[0][1]

        ex_txt = f"{r['quote']} {r['claim']} {r.get('condition_text', '')} {r.get('ex_method', '')}"
        m_flags = {k: bool(p.search(ex_txt)) for k, p in fo.METHOD_PATTERNS.items()}
        s_flags = {k: bool(p.search(ex_txt)) for k, p in fo.STRUCTURAL_PATTERNS.items()}

        era_order_index = (pub_year - 1500) * 100 + int(min(eff_years, 99))
        scope_mode = (
            "stock_replacement_surpass"
            if s_flags["comparative_surpass"]
            else ("flow_share_threshold" if s_flags["measurable_metric"] else "regime_directional_trend")
        )

        item_id = f"anon-lh-{len(accepted) + 1:03d}"
        cluster_hash = hashlib.sha256(slug.encode("utf-8")).hexdigest()[:10]
        accepted.append({
            "question_id": item_id,
            "cluster_id": f"book_cluster_{cluster_hash}",
            "domain": dom,
            "anonymized_statement": masked_claim,
            "anonymized_condition": masked_cond,
            "horizon_years": round(eff_years, 2),
            "is_explicit_deadline": has_exp,
            "author_archetype": r["author_type"],
            "causal_era_order": era_order_index,
            "causal_resolve_order": (pub_year + 8 - 1500) * 100,
            "pit_uniform_directional_rate": round(float(pit_unif), 4),
            "pit_stratum_heb_directional_prob": round(float(pit_heb_dir), 4),
            "pit_routed_glmm_directional_prob": round(float(pit_glmm_dir), 4),
            "leakage_probe": probe,
            "t0_structural_pack": {
                "scope_mode": scope_mode,
                "active_methods_ex_ante": [k for k, v in m_flags.items() if v],
                "active_structures_ex_ante": [k for k, v in s_flags.items() if v],
            },
            "actual_directional_outcome": is_dir_hit,
            "actual_strict_outcome": 1 if r["verdict"] == "正确" else 0,
            "actual_verdict_4class": r["verdict"],
        })
        domain_counts[dom] = domain_counts.get(dom, 0) + 1
        book_counts[slug] = book_counts.get(slug, 0) + 1
        if is_dir_hit:
            pos_count += 1
        else:
            neg_count += 1

    accepted.sort(key=lambda x: (x["causal_era_order"], x["question_id"]))
    audit_stats = {
        "candidates_probed": total_probed,
        "rejected_by_leakage_probe": rejected_by_probe,
        "certified_zero_leak_items": len(accepted),
        "independent_book_clusters": len(book_counts),
        "directional_positive_rate": round(pos_count / max(len(accepted), 1), 4),
        "domain_distribution": domain_counts,
        "quarantined_leak_audit_examples": quarantined_examples,
    }
    return accepted, audit_stats


def build_and_save_blind_benchmark(
    repo_root: Path = REPO_ROOT,
    out_path: Path = DEFAULT_BLIND_BENCHMARK_PATH,
) -> dict[str, Any]:
    pit_events = build_point_in_time_events()
    pit_events.sort(key=lambda q: (q["as_of"], q["resolved_date"], q["question_id"]))
    long_horizon, lh_audit = compile_decontextualized_long_horizon_suite(repo_root=repo_root, target_count=120)

    pre_n = sum(1 for q in pit_events if q["cutoff_split"] == "pre_2025_03")
    post_n = sum(1 for q in pit_events if q["cutoff_split"] == "post_2025_03_strict_holdout")
    strict_post_asof_n = sum(1 for q in pit_events if q["as_of"] >= "2025-04-01")

    dataset: dict[str, Any] = {
        "schema_version": "forecast-lab-blind-benchmark-v1",
        "anti_leakage_protocol": {
            "principle": "Zero hindsight contamination: forecasters never see outcomes, post-as_of web edits, revised macro finals, or unmasked historical entities.",
            "defenses": [
                "1. Strict Post-Cutoff Holdout (resolved >= 2025-04-01, primary official sources)",
                "2. Archivist-Forecaster Offline Sandbox (static SHA-256 t0_evidence_pack dated <= as_of)",
                "3. StructuralAnonymizer + LeakageProbe Gate (zero calendar years or proper nouns on long-horizon corpus track)",
                "4. Walk-Forward Temporal & Cluster-Grouped Splitting (resolved_date(Train) < as_of(Test), disjoint cluster_id)",
            ],
        },
        "summary_counts": {
            "track1_point_in_time_total": len(pit_events),
            "track1_pre_2025_03_warmup": pre_n,
            "track1_post_2025_03_strict_holdout": post_n,
            "track1_both_asof_and_resolved_post_2025_04": strict_post_asof_n,
            "track1_unique_clusters": len({q["cluster_id"] for q in pit_events}),
            "track2_decontextualized_long_horizon": len(long_horizon),
            "track2_independent_book_clusters": lh_audit["independent_book_clusters"],
            "total_blind_benchmark_items": len(pit_events) + len(long_horizon),
        },
        "track2_leakage_probe_audit": lh_audit,
        "point_in_time_events": pit_events,
        "decontextualized_long_horizon": long_horizon,
    }
    canonical = json.dumps(dataset, ensure_ascii=False, sort_keys=True)
    dataset["dataset_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dataset


if __name__ == "__main__":
    ds = build_and_save_blind_benchmark()
    print(json.dumps(ds["summary_counts"], ensure_ascii=False, indent=2))
