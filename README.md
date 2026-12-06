# Agentic Equity Fund

一个长期自主运行的**美股主动投资研究系统**：由 Claude 作为研究员，持续研究真实世界的变化，寻找“市场预期”与“未来实际经营结果”之间的差异，并在**模拟组合**中接受前瞻性检验。

> **第一阶段全部为模拟交易。** 仓库中没有、也不允许加入任何实盘下单接口；实盘需要所有者单独验收并明确授权。
> 本系统的输出是研究记录，不是投资建议；它是否具备选股能力，正是系统要用前瞻记录去验证的问题。

## 它如何工作

```
定时任务（云端 Claude Code 会话）
   └─ 研究代理（CLAUDE.md + .claude/skills/daily-research）
        ├─ 确定性工具层  python -m fund …   ← 数据、账本、模拟组合、评估（本仓库 fund/）
        │     ├─ SEC EDGAR 官方 API（申报文件、XBRL 财务数据、全文检索）
        │     ├─ Yahoo 行情（含分红调整），腾讯行情交叉校验
        │     └─ data/ledger.jsonl  追加写入 + 哈希链，历史不可篡改
        ├─ 网络搜索（新闻、电话会、一致预期、产业数据、论文）
        ├─ lens-* 技能（改编自开源项目的分析清单）
        └─ skeptic 子代理（独立上下文，只拿到投资逻辑编号，专门找反面证据）
```

每日流程：恢复状态 → 结算模拟组合 → 验证到期预测 → 跟踪持仓与投资逻辑 → 机会发现 → （至多一个）深度研究 + 预期差分析 + 独立质疑 → 决策 → 写日志 → 提交并推送。每周总结、每月复盘另有技能。

## 关键机制（由代码强制，而非靠自觉）

| 要求 | 实现 |
|---|---|
| 历史判断不得事后覆盖 | 账本只追加、带哈希链；`fund verify` 同时检查相对 git HEAD 只增不改；投资逻辑修改 = 新版本 |
| 事实必须有来源和日期 | `fact` 类型的因果链环节没有已登记来源（URL+发布日期）则拒绝入库 |
| 投资逻辑要素齐全 | 缺少市场预期、预期差、三情景（概率和为 1）、领先指标、催化剂、失效条件、下次审查日期则拒绝入库 |
| 买入前必须独立质疑 | 只有当前版本通过 skeptic 审查、且至少登记一条可证伪预测的逻辑才能设为 `active`；只有 `active` 才能买入 |
| 预测一次性验证 | 预测登记后不可改，验证只能做一次且必须附来源 |
| 不能用已知价格成交 | 订单在决策之后的第一个开盘价成交，计佣金、监管费、10bp 滑点 |
| 组合约束 | 10 万美元、最多 10 只、单笔目标权重 ≤15%、不加杠杆、不做空 |

## 常用命令

```bash
python -m fund brief            # 仪表盘（同 reports/dashboard.md）
python -m fund due              # 到期预测、待审查逻辑、未成交订单
python -m fund eval             # 评分卡：Brier/校准、超额收益、回撤、成本、稳定性
python -m fund snapshot NVDA    # SEC XBRL 财务 + 推导的 TTM 与估值
python -m fund search '"take-or-pay" uranium' --forms 10-K --start 2026-06-01
python -m fund recall <关键词>   # 检索历史逻辑、信号、笔记与经验
python -m fund doctor           # 账本完整性、记账核对、数据源交叉校验
python -m unittest discover -s tests
```

## 目录

- `fund/` 确定性工具层（纯标准库，无第三方依赖） · `tests/` 单元与端到端测试
- `data/ledger.jsonl` 唯一事实来源（所有来源、信号、逻辑、预测、决策、成交、净值、运行日志）
- `research/` 研究笔记：`journal/` 每日、`companies/`、`industries/`、`reviews/` 周报月报
- `reports/dashboard.md` 自动生成的仪表盘
- `.claude/skills/` 工作流与分析清单 · `.claude/agents/skeptic.md` 独立质疑代理 · `CLAUDE.md` 操作规则
- `docs/ARCHITECTURE.md` 资源调查、架构与决策理由、**已知限制与未验证假设** · `docs/OPERATIONS.md` 调度、预算、恢复、通知

