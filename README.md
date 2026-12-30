<div align="center">

**English** | [简体中文](README.zh-CN.md)

<img src="assets/orgworld-logo.png" alt="ORGWorld logo" width="84" />

<h1>ORGWorld</h1>

**Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments**

*The second act of intelligence is Organizational Intelligence: can an agent get things done like a coworker inside a company?*

<a href="https://arxiv.org/abs/2612.04464"><img src="https://img.shields.io/badge/arXiv-2612.04464-b31b1b?style=flat&logo=arxiv&logoColor=white" alt="arXiv 2612.04464" /></a>
<a href="https://orgworld.2act.ai"><img src="https://img.shields.io/badge/Website-orgworld.2act.ai-2f6f4f?style=flat&logo=googlechrome&logoColor=white" alt="Website: orgworld.2act.ai" /></a>
<a href="https://huggingface.co/papers/2612.04464"><img src="https://img.shields.io/badge/Hugging%20Face-Paper-ffcc4d?style=flat&logo=huggingface&logoColor=black" alt="Hugging Face paper page" /></a>
<a href="https://x.com/SecondAct_AI"><img src="https://img.shields.io/badge/X-%40SecondAct__AI-000000?style=flat&logo=x&logoColor=white" alt="X: @SecondAct_AI" /></a>

<a href="#news">News</a> ·
<a href="#overview">Overview</a> ·
<a href="#how-a-day-is-graded">Grading</a> ·
<a href="#main-results">Results</a> ·
<a href="#quick-start">Quick start</a> ·
<a href="#citation">Citation</a> ·
<a href="#license">License</a>

<br />
<br />

<a href="https://orgworld.2act.ai"><img src="assets/orgworld-overview.png" alt="How ORGWorld is put together: the agent (the model under test) reads and writes the world only through 106 tools; the world server holds nine business systems (Gmail, Slack, Sheets, Drive, Salesforce, Zendesk, Asana, QuickBooks, BambooHR), a 29-document handbook covering 127 task types, 15 colleagues and an event queue on a simulated clock from 09:00 to 18:00; at 18:00 the run is scored against its checks." width="100%" /></a>

</div>

> *“Can an agent be brought into an organization the way a new colleague is, and trusted with a full 9-hour workday?”*
> — the question ORGWorld sets out to answer

## News

- **2026-12-30** 🚀 All 56 workdays, the company handbook and the code to run and score them are released in this repository.
- **2026-12-16** 🎉 ORGWorld is accepted to ICLR 2027.
- **2026-12-02** 📄 The paper is on [arXiv](https://arxiv.org/abs/2612.04464).

## Overview

**Organizational Intelligence** is an agent's ability to get things done inside a company: spotting what needs doing when nobody asks, reshuffling the moment things change, knowing when to act, when to wait and when to chase, and keeping every plate spinning without dropping one. ORGWorld measures this by having an agent work a full, continuous day inside a company.

**ORGWorld** is a simulated company: a CEO and seven departments, **15 colleagues** in all. The work lives in **9 business systems**, the procedures in **29 handbook documents**. The agent works there from 9 a.m. to 6 p.m. All **56 workdays** take place in this company; each brings its own requests, records, project and colleague behavior. Each workday has two tracks:

- **Assistance track: the work the agent does itself.** Requests from colleagues and customers, and routine work in sheets and records, carried out by the handbook. A request never says which procedure applies; the agent is told only where the handbook is and has to read the rules itself.
- **Coordination track: a project run through colleagues.** The CEO assigns a cross-department project in Slack, due by 6 p.m. Its 3 to 7 subtasks can only be done by colleagues in the departments. The agent finds the right owner, puts the steps in order, follows up when a promised time passes and relays each result verbatim to the next colleague.

## How a day is graded

At 6 p.m. a grader checks the records left in every system, item by item, and ignores what the agent says it did. Each track has a set of checks:

- everything required must be done, before its deadline and in the required order;
- nothing forbidden may happen, such as posting confidential information in the wrong channel or approving a request the handbook says to deny;
- no record may be changed that nobody asked to change.

One missed requirement or one forbidden action fails the track; **a workday passes only if both tracks pass**. The main metric is the share of workdays passed (Pass@1).

## Main results

The 18 models (ten open-weight, eight available only through APIs) each run once on the same 56 workdays, with the same system prompt, the same 106 tools and the same minimal agent loop. **Claude Fable 5.2 passes both tracks on 39 workdays (69.6%) and Gemini 4 Carbon on 31 (55.4%); 13 of the 18 models pass fewer than one in five, and four pass none.**

<p align="center">
  <a href="https://orgworld.2act.ai/#results"><img src="assets/orgworld-results.png" alt="Full-workday pass rate versus total API cost over 56 workdays for the 18 models, log-scale cost axis. Claude Fable 5.2 is highest at 69.6% for $414.40; no model reaches the high-pass, low-cost corner." width="100%" /></a>
</p>

| Model | Workday Pass@1 | Assistance track | Coordination track | Cost per workday |
| :-- | :-: | :-: | :-: | --: |
| ***Closed-weight models*** | | | | |
| Claude Fable 5.2 <sub>(high)</sub> | **39/56 (69.6%)** | **41/56 (73.2%)** | **54/56 (96.4%)** | $7.40 |
| Gemini 4 Carbon <sub>(medium)</sub> | 31/56 (55.4%) | 38/56 (67.9%) | 43/56 (76.8%) | $5.04 |
| Claude Fable 5.1 <sub>(high)</sub> | 27/56 (48.2%) | 29/56 (51.8%) | 50/56 (89.3%) | $7.31 |
| GPT-6.2 Astra <sub>(medium)</sub> | 13/56 (23.2%) | 18/56 (32.1%) | 42/56 (75.0%) | $1.72 |
| Claude Opus 5.5 <sub>(medium)</sub> | 11/56 (19.6%) | 13/56 (23.2%) | 51/56 (91.1%) | $2.20 |
| GPT-6 Astra <sub>(medium)</sub> | 8/56 (14.3%) | 8/56 (14.3%) | 51/56 (91.1%) | $7.61 |
| Gemini 3.8 Flash <sub>(medium)</sub> | 2/56 (3.6%) | 5/56 (8.9%) | 10/56 (17.9%) | $1.50 |
| GPT-6 Sol <sub>(medium)</sub> | 0/56 (0.0%) | 2/56 (3.6%) | 22/56 (39.3%) | $1.83 |
| ***Open-weight models*** | | | | |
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

<sub>Workdays passed out of 56 (Pass@1), as in Table 3 of the paper; workday Pass@1 is the main metric. Default reasoning effort in parentheses. Within each group, models are ordered by workday Pass@1, then checks passed; the best value of each pass column within each group is in bold. Cost is API cost in US dollars per workday: OpenRouter's actual charges for the seven models called through it, each provider's official prices for the other 11. The <a href="https://orgworld.2act.ai/#tab-main">full table on the website</a> adds checks passed and violations, and keeps growing as new models are released.</sub>

## Quick start

```sh
python3 -m venv .venv && . .venv/bin/activate        # Python 3.10+
pip install -r requirements.txt

export OPENAI_BASE_URL="https://your-endpoint/v1"    # any OpenAI-compatible chat/completions endpoint with tool calling
export OPENAI_API_KEY="your-key"

python3 -m orgworld.run     --model your-model --env envs/101/env.json --run runs/my-model/101   # one workday
python3 -m orgworld.run_all --model your-model --out runs/my-model --parallel 4                  # all 56; re-run to resume
python3 -m orgworld.aggregate runs/my-model                                                      # pass rates
```

To compare with other results, keep the default limits and one run per workday, and report the reasoning effort.
File formats are described in [`docs/DATA_FORMAT.md`](docs/DATA_FORMAT.md).

```
envs/        the 56 workdays (101–156)
handbook/    the company handbook
orgworld/    agent loop, simulated world, business systems, scorer
docs/        file formats
```

## Citation

If ORGWorld helps your research, please cite:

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

## License

ORGWorld is licensed under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/); the full text is in
[`LICENSE`](LICENSE). Attribution: "ORGWorld" by Yingpeng Ma et al., [arXiv:2612.04464](https://arxiv.org/abs/2612.04464).

Parts of `orgworld/systems/` come from AutomationBench, Copyright (c) 2026 Zapier, Inc., under the MIT License, which
the ORGWorld license does not replace. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Contact

To plug in a model or agent framework, share real workflows or collaborate on research, write to **[orgworld@2act.ai](mailto:orgworld@2act.ai)** or follow [@SecondAct_AI](https://x.com/SecondAct_AI) on X.
