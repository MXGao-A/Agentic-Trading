# 架构、资源选择与决策记录

调查日期：2026-12-06。标注 **[实测]** 的结论来自本项目容器内的真实调用；**[文档]** 来自源码/官方页面；**[未验证]** 表示未能确认。

## 1. 开源资源调查结论

| 资源 | 实际内容 | 许可证 / 维护 | 结论 |
|---|---|---|---|
| anthropics/financial-services | 几乎全是提示词（Skills/Commands/Agents），无构建步骤。equity-research 插件 9 个技能；financial-analysis 插件的 `.mcp.json` 接 12 个**付费**数据 MCP（FactSet、S&P、Daloopa、Morningstar、LSEG 等）；agent 文件写死 `mcp__factset__*` 等工具。多数技能假定交互式（“ask the user”）并输出 DOCX/XLSX。没有质疑/红队技能。**[文档]** | Apache-2.0；2026-11-30 仍在更新 | **改编**：只取 4 个不依赖付费数据的技能（sector-overview、earnings-preview、catalyst-calendar、idea-generation）作为分析清单；不安装插件、不接其 MCP。initiating-coverage / earnings-analysis / dcf-model 体量大且绑定 DOCX/Excel 与逐步向用户确认，不适合无人值守，未采用。 |
| prof-little-bear/cc-equity-research | 15 个“community lens”提示词 + 上游 Anthropic 技能的旧拷贝；`.mcp.json` 指向第三方网关 `gateway.drillr.ai`（需交互认证，额度与来源不明）。**[文档]** | Apache-2.0；仅 1 次提交（2026-05-13） | **改编**：取 10 个只依赖申报文件的 lens（财务取证、披露质量、商业模式、管理层、业绩评分、逻辑检查、事件雷达、供应链、替代标的、主题）；不接 drillr 网关，不用其 CLAUDE.md。 |
| exa-labs/exa-mcp-server | 托管 MCP `mcp.exa.ai`：`web_search_exa`、`web_fetch_exa`、可选高级搜索；匿名可用但按 IP 限流（代码默认 50 次/天，实际部署值未公布）；有 Agnost 遥测（不含输入输出）。**[文档]** | MIT；活跃 | **暂不安装**：会话已内置网络搜索，功能重叠；共享出口 IP 的匿名额度不可靠。若日后搜索质量成为瓶颈，再加 `mcp.exa.ai`（建议免费 Key，用请求头而非 URL 传递）。 |
| financial-datasets/mcp-server | 376 行 FastMCP：三张报表、股价、新闻、SEC 申报；无一致预期/纪要。API 无免费层，约 $0.01–0.04/次。**[文档]** | MIT；2025-06 后未更新 | **不采用**：需付费 Key，且同样数据可免费直连 SEC XBRL 与行情接口。 |
| SEC EDGAR 官方 API | submissions、XBRL companyfacts/companyconcept/frames、company_tickers、全文检索；无需 Key；≤10 次/秒；需描述性 User-Agent；申报后数据延迟 <1 分钟。**[实测]** | 官方、免费 | **核心数据源**：`fund/sec.py` 直接调用。 |
| edgartools | 成熟的 EDGAR Python 库，带 MCP。**[文档]** | MIT；活跃 | **暂不引入**：功能强但依赖重（pandas 等）。当前 200 行标准库实现已覆盖所需能力；若需要解析分部数据/13F/Form 4，再引入。 |
| Yahoo chart API | 日线 OHLC + 分红调整收盘价，无需 Key。**[实测]** 非官方接口，无 SLA。 | — | **行情主源**；腾讯行情接口作独立交叉校验 **[实测]**。Stooq 现在要求浏览器验证，无头环境不可用 **[实测]**。 |
| ai-hedge-fund / TradingAgents / FinRobot | 演示性质，依赖付费数据或多模型 Key。**[文档]** | — | 不采用。 |

原则：只装真正用得上的；外部提示词视为不可信输入，固定在已审查的提交版本（`third_party/NOTICE.md`），不自动同步。

## 2. 架构

**分工**

- **确定性程序（`fund/`）**：一切需要准确和可审计的东西——数据获取、TTM/估值计算、登记校验、撮合、记账、评估。纯标准库，17 项测试覆盖。
- **一个研究代理**：完整执行每日流程（发现→推理→深度研究→预期差→决策→跟踪）。
- **一个独立 Skeptic 子代理**：全新上下文，只收到逻辑编号，自己重新取数、自己搜反面证据，返回结构化审查。登记规则强制“未通过审查不得买入”。
- **Skills**：工作流（daily-research、deep-dive、expectation-gap、weekly-review、monthly-review）+ 15 个分析清单（lens-*）。
- **MCP**：当前零个。数据全部走 `fund` 命令行，减少权限面与故障点。

没有采用多代理“投委会”、组合优化器、风险模型或因子库：没有证据表明它们能改善研究质量，按约定先不加。

**持久化数据库 = `data/ledger.jsonl`**（追加写入、SHA-256 哈希链）。记录类型：

`source` 原始来源 · `signal` 潜在机会 · `thesis`/`thesis_revision`/`thesis_status` 投资逻辑及其版本与状态 · `review` 质疑审查 · `prediction`/`resolution` 可证伪预测与验证 · `checkin` 跟踪 · `decision`/`order`/`fill`/`order_close` 决策与模拟交易 · `nav` 每日净值与持仓 · `lesson` 经验 · `note` 研究笔记登记（含文件哈希） · `run_start`/`run_end` 运行日志与用量。

当前状态由重放账本得到（`registry.State`、`portfolio.Book`），因此不存在“状态与历史不一致”。检索用 `fund recall`（关键词，经验优先）。数据量到几千条之前不需要独立数据库引擎。

**模拟组合记账**：持仓以“分红调整单位”计，分红与拆股自动再投资（总回报）；基准 SPY 与行业 ETF 同口径。Yahoo 在每次分红后会重定基调整价，结算时按上一条净值记录使用的调整价重新对齐，保证净值序列连续（有测试）。

## 3. 重大决策与理由

| 决策 | 理由 |
|---|---|
| 调度用 Claude Code 云端定时任务，而非 Agent SDK 自建服务器 / GitHub Actions / Managed Agents | 不需要 API Key 和服务器，使用现有订阅额度；状态在 git，天然持久；内置搜索与子代理。代价：无法在会话内计量 token 成本；研究预览功能，存在平台变更风险。Managed Agents 与 Actions 需要 API Key 按量计费，留作日后迁移选项（仓库结构不依赖具体调度器）。 |
| JSONL 哈希链账本，而非 SQLite | 可读、可 diff、git 友好，满足“不可事后覆盖”的硬约束；实现极小。 |
| 直连 SEC/Yahoo，而非数据 MCP | 免费、官方一手、无 Key；可单元测试；少一个故障点。 |
| 订单以“目标权重”表达，次日开盘成交 | 简单透明；杜绝用已知收盘价成交的前视偏差。 |
| 网络白名单最小化 | SEC、Yahoo、腾讯行情，加 11 个一手来源域名（CMS、FDA、美联储、联邦公报、EIA、BLS、Census、财政部、三家新闻稿通讯社），云环境 `agentic-trading`。 |
| 通用 SEC User-Agent 占位值 | 不在未经同意的情况下把所有者邮箱发给外部服务；由所有者自行设置环境变量。 |

## 4. 已知限制、数据缺口与未验证假设

1. **没有可靠的分析师一致预期与预期修正数据源**。Yahoo 的 quoteSummary 需要 cookie/crumb（401）**[实测]**；当前只能靠网络搜索到的二手汇总数字 + 价格隐含预期反推。这是“预期差分析”质量的最大短板。
2. **没有电话会纪要 API**。依赖网络搜索可得的纪要/报道与 8-K 新闻稿；可能不完整。
3. **Yahoo 行情为非官方接口**，可能限流或变更；已有腾讯行情做交叉校验，但两者都无 SLA。未接入有授权的行情备份（Tiingo 免费 Key 可解决）。
4. **XBRL 推导值有局限**：TTM 由“上财年 + 本年累计 − 去年同期累计”推导；多类别股份公司封面股数可能只含一类，市值可能偏低；公司更换 XBRL 标签会导致数据陈旧（`snapshot` 会给出警告）。关键数字须对照原始申报文件。
5. **撮合是近似**：以开盘价 + 10bp 滑点成交，不模拟流动性、盘前跳空之外的冲击、停牌细节；小盘股实际成本可能更高。退市/并购现金对价未专门处理（数据缺失时订单过期、持仓按最后价格结转，需人工处理）。
6. **个股收益归因为近似**（资金加权、从首次买入起算的基准对比）。
7. **运行成本不可在会话内精确计量**，只有用量代理指标。
8. **研究质量本身未经验证**：系统刚启动，没有任何已验证的预测；评分卡在样本积累前没有统计意义。LLM 可能产生看似合理但错误的推理——来源登记、Skeptic 审查与到期强制复盘是缓解手段，不是保证。
9. **调度依赖单一云会话的长期存活**与研究预览功能；若该会话失效，需要新会话接续（状态无损，但需重新创建定时任务）。
10. **FRED 无 Key 接口不可用**：连接与 TLS 握手成功但对方不返回数据（疑似对云端出口的反爬限制）**[实测]**；需改用带免费 Key 的官方 API，`fund` 尚未封装宏观数据命令。
11. **子代理无法打开白名单之外的网页**：首轮研究中，SEC 之外的事实（政策文件、商品价格、卖方观点）只能来自搜索摘要，已全部标注为二手来源。扩充一手来源域名白名单可缓解，需所有者批准。
12. **首轮运行超出软预算**（约 62 次搜索，上限 40），因同时启动了三个全市场扫描；预算目前只是自报+记录，不是硬性拦截。
13. ~~Skeptic 看不到关联预测~~ 已修复：`fund show T-xxxx` 现在一并显示该逻辑的预测。
14. **评分与概率依据让判断可追溯，但没有让判断变客观**：triage 的 1-5 分和“基准率的调整幅度”仍是研究员的判断；权重（0.30/0.25/0.20/0.15/0.10）和 3.5 分门槛是先验设定，未经数据校准，月度复盘在积累约 10 个已了结案例后才有依据调整。
15. **首轮的 T-0001 及 P-0001..P-0005 登记于新规则之前**，没有评分记录和概率依据；评分卡把它们归为 `basis:legacy_unstated`。T-0001 若要修订，必须补齐概率依据。


## Worldview layer (added 2026-12-06)
`research/worldview.md` sits above theses: explicit, probabilistic beliefs about how industries change, each tested
by predictions tagged `view: W-xx` and scored separately in `fund eval`. The agent itself does not learn between
runs; what accumulates is this file, the industry files and the scored record. Limitation: feedback is slow
(months to years) and the sample per belief is small, so early scores say little.
