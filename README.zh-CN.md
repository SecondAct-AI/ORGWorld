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

<a href="#动态">动态</a> ·
<a href="#概览">概览</a> ·
<a href="#一天怎么判">判分</a> ·
<a href="#主要结果">结果</a> ·
<a href="#快速开始">快速开始</a> ·
<a href="#引用">引用</a> ·
<a href="#许可证">许可证</a>

<br />
<br />

<a href="https://orgworld.2act.ai/zh/"><img src="assets/orgworld-overview.zh-CN.png" alt="ORGWorld 的结构：被测模型作为 Agent，只能通过 106 个工具读写各系统；世界服务器里有 9 个业务系统（Gmail、Slack、Sheets、Drive、Salesforce、Zendesk、Asana、QuickBooks、BambooHR）、29 份手册（127 类任务）、15 位同事和按模拟时钟从 09:00 到 18:00 到来的事件队列；18:00 收工后逐条核对检查项评分。" width="100%" /></a>

</div>

> *“能不能像引入一位新同事一样，把一个 Agent 带进组织，并放心把完整 9 小时的工作交给它？”*
> — ORGWorld 想回答的问题

## 动态

- **2026-12-30** 🚀 全部 56 个工作日、公司手册、跑题和判分代码已在本仓库发布。
- **2026-12-16** 🎉 ORGWorld 被 ICLR 2027 接收。
- **2026-12-02** 📄 论文上线 [arXiv](https://arxiv.org/abs/2612.04464)。

## 概览

**组织智能**，是 Agent 在一家公司里把事办成的能力：没人交代，也能发现该做什么；情况一变，马上重排先后；什么时候动手、什么时候等、什么时候去催，心里有数；几件事同时推进，一件不落。ORGWorld 通过让 Agent 在一家公司里连续进行一整天的工作来衡量这一点。

**ORGWorld** 是一家模拟公司：一位 CEO 和 7 个部门，共 **15 位同事**；工作分布在 **9 个业务系统**里，办事流程写在 **29 份手册**里。Agent 在这里从早上 9 点干到下午 6 点。**56 个工作日**都在这家公司里，每天的请求、记录、项目和同事各不相同。每个工作日有两条线：

- **协助线：自己动手办的事。** 同事和客户的请求、表格和记录里的例行工作，Agent 照手册亲自办完。请求里不会写该走哪个流程；Agent 只知道手册在哪，规定要自己去读。
- **协调线：协调同事办的项目。** CEO 在 Slack 里交代一个跨部门项目，下午 6 点前完成。3 到 7 个子任务只能由各部门的同事做。Agent 要找对人、排好先后、到点催办，并把上游的结果原话转给下游。

## 一天怎么判

下午 6 点收工后，评分程序逐条核对各系统里留下的记录，不看 Agent 自己说做了什么。每条线有一组检查项：

- 必做的事要全部做到，而且要在截止前、按要求的先后做到；
- 不该做的事一件也不能做，例如把保密信息发错频道、批准手册规定要拒绝的申请；
- 不能改动没有人要求改的记录。

漏了一项或做了一件不该做的事，这条线就不通过；**两条线都通过，这一天才算通过**。主指标是通过的工作日所占比例（Pass@1）。

## 主要结果

18 个模型（10 个开放权重，8 个只能通过接口调用）在同样的 56 个工作日上各跑一次，用同一个系统提示、同样的 106 个工具和同一个极简代理循环。**Claude Fable 5.2 两条线都通过 39 个工作日（69.6%），Gemini 4 Carbon 通过 31 个（55.4%）；18 个模型里有 13 个不到五分之一，其中 4 个一个工作日也没通过。**

<p align="center">
  <a href="https://orgworld.2act.ai/zh/#results"><img src="assets/orgworld-results.zh-CN.png" alt="18 个模型的完整工作日通过率与 56 个工作日总 API 成本（对数刻度）。Claude Fable 5.2 最高，69.6%，成本 $414.40；成本更低、通过率更高的角落没有模型到达。" width="100%" /></a>
</p>

## 快速开始

```sh
python3 -m venv .venv && . .venv/bin/activate        # Python 3.10+
pip install -r requirements.txt

export OPENAI_BASE_URL="https://your-endpoint/v1"    # any OpenAI-compatible chat/completions endpoint with tool calling
export OPENAI_API_KEY="your-key"

python3 -m orgworld.run     --model your-model --env envs/101/env.json --run runs/my-model/101   # 跑一个工作日
python3 -m orgworld.run_all --model your-model --out runs/my-model --parallel 4                  # 跑全部 56 个；中断后重跑同一命令即可续上
python3 -m orgworld.aggregate runs/my-model                                                      # 汇总通过率
```

要和其他结果比较，请用默认上限、每个工作日跑一次，并注明推理强度。
文件格式见 [`docs/DATA_FORMAT.md`](docs/DATA_FORMAT.md)。

```
envs/        56 个工作日（101–156）
handbook/    公司手册
orgworld/    代理循环、模拟世界、业务系统、判分
docs/        文件格式说明
```

## 引用

如果 ORGWorld 对你的研究有帮助，请引用：

```bibtex
@article{ma2026orgworld,
  title={ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments},
  author={Ma, Yingpeng and Leng, Yifei and Huang, Yixin and Chen, Yurun and Song, Chiyu and Liu, Shudong and Zhao, Jianing and Shi, Pu and Yang, Xinyi and Li, Yafu and Yan, Jianhao and Luo, Yun and Kong, Dehan and Wong, Derek F.},
  journal={arXiv preprint arXiv:2612.04464},
  year={2026}
}
```

Ma, Y., Leng, Y., Huang, Y., Chen, Y., Song, C., Liu, S., Zhao, J., Shi, P., Yang, X., Li, Y., Yan, J., Luo, Y., Kong, D., & Wong, D. F. (2026). ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments. *arXiv preprint arXiv:2612.04464*.

## 许可证

ORGWorld 采用 [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) 许可，全文见 [`LICENSE`](LICENSE)。
署名方式：“ORGWorld” by Yingpeng Ma et al.，[arXiv:2612.04464](https://arxiv.org/abs/2612.04464)。

`orgworld/systems/` 中部分代码来自 AutomationBench（Copyright (c) 2026 Zapier, Inc.），沿用其 MIT 许可证，
不受 ORGWorld 许可证覆盖。见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。

## 联系我们

想接入自己的模型或 Agent 框架、提供真实的工作流程，或一起做研究，欢迎写信到 **[orgworld@2act.ai](mailto:orgworld@2act.ai)**，也可以在 X 上关注 [@SecondAct_AI](https://x.com/SecondAct_AI)。
