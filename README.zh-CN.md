<div align="center">

[English](README.md) | **简体中文**

<img src="assets/orgworld-logo.png" alt="ORGWorld 标志" width="84" />

<h1>ORGWorld</h1>

**Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments**

*下半场的智能，是组织智能（Organizational Intelligence）：Agent 能不能像同事一样，在公司里把事办成？*

<a href="https://arxiv.org/abs/2612.04464"><img src="https://img.shields.io/badge/arXiv-2612.04464-b31b1b?style=flat&logo=arxiv&logoColor=white" alt="arXiv 2612.04464" /></a>
<a href="https://orgworld.2act.ai/zh/"><img src="https://img.shields.io/badge/%E7%BD%91%E7%AB%99-orgworld.2act.ai-2f6f4f?style=flat&logo=googlechrome&logoColor=white" alt="网站：orgworld.2act.ai" /></a>
<a href="https://huggingface.co/papers/2612.04464"><img src="https://img.shields.io/badge/Hugging%20Face-%E8%AE%BA%E6%96%87%E9%A1%B5-ffcc4d?style=flat&logo=huggingface&logoColor=black" alt="Hugging Face 论文页" /></a>
<a href="https://x.com/SecondAct_AI"><img src="https://img.shields.io/badge/X-%40SecondAct__AI-000000?style=flat&logo=x&logoColor=white" alt="X：@SecondAct_AI" /></a>
<a href="#发布状态"><img src="https://img.shields.io/badge/%E7%8E%AF%E5%A2%83-%E5%B7%B2%E5%85%AC%E5%BC%80%206%20%E4%B8%AA-1f6feb?style=flat" alt="环境：已公开 6 个" /></a>

<a href="#概览">概览</a> ·
<a href="#难在哪里">难在哪里</a> ·
<a href="#一天怎么判">判分</a> ·
<a href="#主要结果">结果</a> ·
<a href="#在网站上查看">网站</a> ·
<a href="#发布状态">发布状态</a> ·
<a href="#引用">引用</a>

<br />
<br />

<a href="https://orgworld.2act.ai/zh/"><img src="assets/orgworld-overview.zh-CN.png" alt="ORGWorld 的结构：被测模型作为 Agent，只能通过 106 个工具读写各系统；世界服务器里有 9 个业务系统（Gmail、Slack、Sheets、Drive、Salesforce、Zendesk、Asana、QuickBooks、BambooHR）、29 份手册（127 类任务）、15 位同事和按模拟时钟从 09:00 到 18:00 到来的事件队列；18:00 收工后逐条核对检查项评分。" width="100%" /></a>

</div>

> *“能不能像引入一位新同事一样，把一个 Agent 带进组织，并放心把完整 9 小时的工作交给它？”*
> — ORGWorld 想回答的问题

## 概览

**组织智能**，是 Agent 在一家公司里把事办成的能力：没人交代，也能发现该做什么；情况一变，马上重排先后；什么时候动手、什么时候等、什么时候去催，心里有数；几件事同时推进，一件不落。ORGWorld 通过让 Agent 在一家公司里连续进行一整天的工作来衡量这一点。

在公司里，同事发来消息，客户来信，表格里多出新的一行，活一整天都在冒出来；有的活没人提醒，有的要等别人先交付，有的要催了才动。

**ORGWorld** 是一家模拟公司：一位 CEO 和 7 个部门，共 **15 位同事**；工作分布在 **9 个业务系统**里，办事流程写在 **29 份手册**里。Agent 在这里从早上 9 点干到下午 6 点。**56 个工作日**都在这家公司里，每天的请求、记录、项目和同事各不相同。每个工作日有两条线：

- **协助线：自己动手办的事。** 同事和客户的请求、表格和记录里的例行工作，Agent 照手册亲自办完。请求里不会写该走哪个流程；Agent 只知道手册在哪，规定要自己去读。
- **协调线：协调同事办的项目。** CEO 在 Slack 里交代一个跨部门项目，下午 6 点前完成。3 到 7 个子任务只能由各部门的同事做。Agent 要找对人、排好先后、到点催办，并把上游的结果原话转给下游。

两条线的工作随模拟时钟陆续到来，56 个工作日共 351 个事件；也有的工作没有任何事件，要 Agent 自己从记录里查出来。

## 难在哪里

818 次未通过的运行中，97.9% 至少漏了一条必做检查。运行记录里反复出现三类问题。

1. **没人提醒的工作。** 协助线有些工作是白天加进表格的新行，或记录里早就写着的到期日，没有任何人提醒。这类工作只占协助线必做检查的 14.8%，却占未满足检查的 40.8%。
2. **要催才动的同事。** 同事答应的时间过了，Agent 要回到派活的线程去催；没人催，这件事当天就搁下了。507 条未通过的协调线里，315 条（62%）第一个决定结果的失败出在跟进上。
3. **交代清楚的要求，它不照做。** 136 号工作日里，人事经理写明新来的是外包：不建人事档案，只要让 IT 开好账号。Claude Fable 5.2 却照着正式员工的入职模板派活，账号一直没开。

## 一天怎么判

下午 6 点收工后，评分程序逐条核对各系统里留下的记录，不看 Agent 自己说做了什么。每条线有一组检查项：

- 必做的事要全部做到，而且要在截止前、按要求的先后做到；
- 不该做的事一件也不能做，例如把保密信息发错频道、批准手册规定要拒绝的申请；
- 不能改动没有人要求改的记录。

漏了一项或做了一件不该做的事，这条线就不通过；**两条线都通过，这一天才算通过**。主指标是通过的工作日所占比例（Pass@1）。7 位专家交叉审阅了全部 56 个工作日，每个工作日 4 人，并用和 Agent 相同的工具亲手做完，对照模型的操作核对判分。

## 主要结果

18 个模型（10 个开放权重，8 个只能通过接口调用）在同样的 56 个工作日上各跑一次，用同一个系统提示、同样的 106 个工具和同一个极简代理循环。**Claude Fable 5.2 两条线都通过 39 个工作日（69.6%），Gemini 4 Carbon 通过 31 个（55.4%）；18 个模型里有 13 个不到五分之一，其中 4 个一个工作日也没通过。**

<p align="center">
  <a href="https://orgworld.2act.ai/zh/#results"><img src="assets/orgworld-results.zh-CN.png" alt="18 个模型的完整工作日通过率与 56 个工作日总 API 成本（对数刻度）。Claude Fable 5.2 最高，69.6%，成本 $414.40；成本更低、通过率更高的角落没有模型到达。" width="100%" /></a>
</p>

| 模型 | 完整工作日 Pass@1 | 协助线 | 协调线 | 每个工作日成本 |
| :-- | :-: | :-: | :-: | --: |
| ***闭源模型*** | | | | |
| Claude Fable 5.2 <sub>(high)</sub> | **39/56 (69.6%)** | **41/56 (73.2%)** | **54/56 (96.4%)** | $7.40 |
| Gemini 4 Carbon <sub>(medium)</sub> | 31/56 (55.4%) | 38/56 (67.9%) | 43/56 (76.8%) | $5.04 |
| Claude Fable 5.1 <sub>(high)</sub> | 27/56 (48.2%) | 29/56 (51.8%) | 50/56 (89.3%) | $7.31 |
| GPT-6.2 Astra <sub>(medium)</sub> | 13/56 (23.2%) | 18/56 (32.1%) | 42/56 (75.0%) | $1.72 |
| Claude Opus 5.5 <sub>(medium)</sub> | 11/56 (19.6%) | 13/56 (23.2%) | 51/56 (91.1%) | $2.20 |
| GPT-6 Astra <sub>(medium)</sub> | 8/56 (14.3%) | 8/56 (14.3%) | 51/56 (91.1%) | $7.61 |
| Gemini 3.8 Flash <sub>(medium)</sub> | 2/56 (3.6%) | 5/56 (8.9%) | 10/56 (17.9%) | $1.50 |
| GPT-6 Sol <sub>(medium)</sub> | 0/56 (0.0%) | 2/56 (3.6%) | 22/56 (39.3%) | $1.83 |
| ***开放权重模型*** | | | | |
| Kimi-K3.1-Pro <sub>(max)</sub> | **27/56 (48.2%)** | **29/56 (51.8%)** | **49/56 (87.5%)** | $3.47 |
| MiMo-V2.6-Pro <sub>(default)</sub> | 7/56 (12.5%) | 18/56 (32.1%) | 20/56 (35.7%) | $0.16 |
| Qwen3.8-Max <sub>(xhigh)</sub> | 6/56 (10.7%) | 12/56 (21.4%) | 26/56 (46.4%) | $3.02 |
| GLM-5.3 <sub>(max)</sub> | 5/56 (8.9%) | 15/56 (26.8%) | 14/56 (25.0%) | $3.68 |
| Kimi-K3 <sub>(max)</sub> | 5/56 (8.9%) | 13/56 (23.2%) | 21/56 (37.5%) | $3.92 |
| MiniMax-M3.1-Flash <sub>(max)</sub> | 5/56 (8.9%) | 7/56 (12.5%) | 20/56 (35.7%) | $0.25 |
| DeepSeek-V4.1-Flash-1017 <sub>(high)</sub> | 4/56 (7.1%) | 14/56 (25.0%) | 12/56 (21.4%) | $0.10 |
| Hy4-preview <sub>(high)</sub> | 0/56 (0.0%) | 6/56 (10.7%) | 6/56 (10.7%) | $0.68 |
| DeepSeek-V4.1-Flash <sub>(high)</sub> | 0/56 (0.0%) | 5/56 (8.9%) | 9/56 (16.1%) | $0.09 |
| MiniMax-M3 <sub>(default)</sub> | 0/56 (0.0%) | 0/56 (0.0%) | 1/56 (1.8%) | $0.58 |

<sub>56 个工作日中通过的个数（Pass@1），同论文表 3；完整工作日 Pass@1 是主指标。括号内为默认推理强度。组内按完整工作日通过率、再按检查项通过率排序；每个通过率列在组内最好的值加粗。成本为每个工作日的 API 费用（美元）：经 OpenRouter 调用的 7 个模型按 OpenRouter 实际扣费计，其余 11 个按各家官方标价计。<a href="https://orgworld.2act.ai/zh/#tab-main">网站上的完整结果表</a>另有检查项通过率和违规两类指标，新模型发布后会补跑。</sub>

## 在网站上查看

| 页面 | 内容 |
| :-- | :-- |
| 📊 **[结果](https://orgworld.2act.ai/zh/#results)** | 通过率与成本、完整结果表，以及失败在哪里。 |
| 🏢 **[环境](https://orgworld.2act.ai/zh/environments/)** | 已公开的 6 个工作日：当天要做什么、怎么判分。 |
| ▶️ **[回放](https://orgworld.2act.ai/zh/traces/)** | 每个公开工作日上全部 18 个模型的运行：工具调用、推理，以及检查项在哪一刻满足。 |
| 🎮 **[上岗试玩](https://orgworld.2act.ai/zh/play/)** | 从 6 个工作日里挑一天，当这家公司的 Agent，从早上 9 点干到下午 6 点；下班时用同样的检查项打分，和 18 个模型在同一天的成绩放在一起比。 |
| ✍️ **[博客](https://orgworld.2act.ai/zh/blog/)** | [ORGWorld 结果详解](https://orgworld.2act.ai/zh/blog/results-in-detail/)：两条线各自的结果、违规、评分与质量控制。 |

## 发布状态

**56 个工作日中已有 6 个在网站公开。** 每个环境页都有当天的系统提示和开场消息、起始数据、公司手册、一天的时间线、检查清单、参考步骤，以及全部 18 个模型的回放。这 6 天也都可以在[上岗试玩页](https://orgworld.2act.ai/zh/play/)亲自上岗。

| 环境 | 公司 | 这一天 |
| :-: | :-- | :-- |
| [103](https://orgworld.2act.ai/zh/environments/103/) | Highland Anchor Ventures | 一位客户的流失 |
| [105](https://orgworld.2act.ai/zh/environments/105/) | Kestrel Lantern Associates | IT 故障日 |
| [116](https://orgworld.2act.ai/zh/environments/116/) | Marlow Windrow Ventures | 一张没写供应商的升降桌 |
| [118](https://orgworld.2act.ai/zh/environments/118/) | Clearwater Harbor Group | 员工花钱之后 |
| [132](https://orgworld.2act.ai/zh/environments/132/) | Stonebridge Beacon Co. | 两个信用冻结的客户 |
| [138](https://orgworld.2act.ai/zh/environments/138/) | Ironbridge Orchard Co. | 身份核验日 |

其余 50 个工作日和评测代码会在之后发布到这个仓库，关注（Watch）本仓库即可收到通知。完整方法见[论文](https://arxiv.org/abs/2612.04464)。

## 引用

如果 ORGWorld 对你的研究有帮助，请引用：

```bibtex
@misc{ma2026orgworldbenchmarkingaiagents,
      title={ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments}, 
      author={Yingpeng Ma and Yifei Leng and Yixin Huang and Yurun Chen and Chiyu Song and Shudong Liu and Jianing Zhao and Pu Shi and Xinyi Yang and Yafu Li and Jianhao Yan and Yun Luo and Dehan Kong and Derek F. Wong},
      year={2026},
      eprint={2612.04464},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2612.04464}, 
}
```

## 联系我们

想接入自己的模型或 Agent 框架、提供真实的工作流程，或一起做研究，欢迎写信到 **[orgworld@2act.ai](mailto:orgworld@2act.ai)**，也可以在 X 上关注 [@SecondAct_AI](https://x.com/SecondAct_AI)。
