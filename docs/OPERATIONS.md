# 运行与运维

## 调度

系统由 Claude Code 云端**定时任务**驱动（不依赖本地电脑）。当前配置见本文件末尾“当前定时任务”。

- 每日研究：美股交易日收盘后（美东时间晚间），执行 `daily-research` 技能。
- 每周总结：周六，执行 `weekly-review`；若为当月第一个周六，再执行 `monthly-review`。
- 修改频率/时间：在 Claude 中说“把每日研究改到 X 点”或“暂停定时任务”，或在 claude.ai/code 的定时任务列表中直接修改/停用。

## 预算

`fund/config.py` 的 `BUDGET` 定义每次运行的软上限（搜索次数、深度研究数、子代理数、分钟数）。代理在 `fund run end --usage` 中自报用量，超限会被记入运行日志（`over_budget`），月度复盘汇总。
云端会话内无法读取 token/美元消耗，实际费用请在 Claude 用量页面查看；所有数据源均为免费接口。

## 失败重试与状态恢复

- 数据请求：指数退避重试 4 次；SEC 请求限速 <10 次/秒。
- 运行级：`fund run start` 发现上次运行没有 `run_end` 时自动标记为 failed；`fund settle` 幂等，会补记缺失交易日的成交与净值；到期事项由 `fund due` 重新列出，所以漏跑一天不会丢状态。
- 所有状态都在 git 仓库；任何新会话克隆后读 `CLAUDE.md` 即可接续。
- `fund doctor` 每次运行先执行：账本哈希链、相对 git 只增不改、现金守恒、净值加总、两个行情源交叉校验（偏差 >2% 报警）、SEC 可达性。

## 异常通知

运行失败/部分完成、账本或数据完整性问题、新的买入/清仓、投资逻辑失效时，代理发送推送通知；周报月报发送摘要。

## 所有者需要/可以做的事

1. **（建议）设置 SEC User-Agent**：SEC 要求自动化访问在 User-Agent 中提供联系方式。在云环境 `agentic-trading` 的环境变量中添加 `SEC_USER_AGENT="你的名字 你的邮箱"`。未设置时使用通用占位值，目前可用，但有被限流的风险。
2. **（可选，免费）补齐一致预期/电话会纪要缺口**：注册 Finnhub（finnhub.io/register，60 次/分钟）或 Alpha Vantage（25 次/天）的免费 Key，告诉 Claude“我要添加 Finnhub key”，它会弹出安全表单保存（Key 不进入对话和仓库）。
3. **（可选，付费，需你明确授权）** FMP / financialdatasets.ai 等可提供纪要与预期数据；系统不会自行购买。
4. **实盘**：不在第一阶段范围内。

## 当前定时任务（2026-12-06 创建）

| 任务 | 时间 | 内容 |
|---|---|---|
| Agentic Equity Fund - daily research | 周一至周五 18:47 美东时间 | `daily-research` 技能全流程 |
| Agentic Equity Fund - weekly and monthly review | 周六 10:23 美东时间 | `weekly-review`；每月第一个周六追加 `monthly-review` |

两个任务都绑定在创建它们的这个云端会话上（唤醒同一会话继续执行），因此始终推送到同一分支 `claude/wonderful-feynman-d2aria`，状态连续。
代价：依赖该会话长期存在；若会话被归档，需要在新会话中重新创建定时任务（仓库状态不受影响）。
备选方案：把分支合并到 `main` 后改为“每次触发新建会话”，可获得更干净的上下文和系统级完成通知，但需要所有者决定合并策略。
