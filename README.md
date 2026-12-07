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
<a href="#release-status"><img src="https://img.shields.io/badge/Environments-6%20public-1f6feb?style=flat" alt="Environments: 6 public" /></a>

<a href="#overview">Overview</a> ·
<a href="#what-makes-it-hard">What makes it hard</a> ·
<a href="#how-a-day-is-graded">Grading</a> ·
<a href="#main-results">Results</a> ·
<a href="#explore-on-the-website">Explore</a> ·
<a href="#release-status">Release status</a> ·
<a href="#citation">Citation</a>

<br />
<br />

<a href="https://orgworld.2act.ai"><img src="assets/orgworld-overview.png" alt="How ORGWorld is put together: the agent (the model under test) reads and writes the world only through 106 tools; the world server holds nine business systems (Gmail, Slack, Sheets, Drive, Salesforce, Zendesk, Asana, QuickBooks, BambooHR), a 29-document handbook covering 127 task types, 15 colleagues and an event queue on a simulated clock from 09:00 to 18:00; at 18:00 the run is scored against its checks." width="100%" /></a>

</div>

> *“Can an agent be brought into an organization the way a new colleague is, and trusted with a full 9-hour workday?”*
> — the question ORGWorld sets out to answer

## Overview

**Organizational Intelligence** is an agent's ability to get things done inside a company: spotting what needs doing when nobody asks, reshuffling the moment things change, knowing when to act, when to wait and when to chase, and keeping every plate spinning without dropping one. ORGWorld measures this by having an agent work a full, continuous day inside a company.

In a company, a colleague sends a message, a customer writes in, a new row appears in a sheet, and work keeps arriving all day. Some of it nobody mentions, some waits on someone else's delivery, and some moves only when chased.

**ORGWorld** is a simulated company: a CEO and seven departments, **15 colleagues** in all. The work lives in **9 business systems**, the procedures in **29 handbook documents**. The agent works there from 9 a.m. to 6 p.m. All **56 workdays** take place in this company; each brings its own requests, records, project and colleague behavior. Each workday has two tracks:

- **Assistance track: the work the agent does itself.** Requests from colleagues and customers, and routine work in sheets and records, carried out by the handbook. A request never says which procedure applies; the agent is told only where the handbook is and has to read the rules itself.
- **Coordination track: a project run through colleagues.** The CEO assigns a cross-department project in Slack, due by 6 p.m. Its 3 to 7 subtasks can only be done by colleagues in the departments. The agent finds the right owner, puts the steps in order, follows up when a promised time passes and relays each result verbatim to the next colleague.

Work on both tracks arrives on a simulated clock, 351 events across the 56 workdays; some work comes with no event at all, and the agent has to find it in the records.

## What makes it hard

Of the 818 failed runs, 97.9% leave at least one required piece of work undone. Three kinds of problem recur.

1. **Work nobody mentions.** Some assistance-track work is a row added to a sheet during the day or a due date already in the records, with no reminder from anyone. It makes up 14.8% of the assistance track's requirement checks but 40.8% of the failed ones.
2. **Colleagues who need chasing.** When a colleague's promised time passes, the agent has to follow up in the thread where it assigned the work; if nobody does, the work is set aside for the day. Of the 507 failed coordination tracks, 315 (62%) first fail on a follow-up.
3. **Plain instructions, overridden.** In environment 136, the HR manager states that the newcomer is a contractor: no HR record, and IT only needs to set up the accounts. Claude Fable 5.2 follows the employee onboarding template anyway, and the accounts never get set up.

## How a day is graded

At 6 p.m. a grader checks the records left in every system, item by item, and ignores what the agent says it did. Each track has a set of checks:

- everything required must be done, before its deadline and in the required order;
- nothing forbidden may happen, such as posting confidential information in the wrong channel or approving a request the handbook says to deny;
- no record may be changed that nobody asked to change.

One missed requirement or one forbidden action fails the track; **a workday passes only if both tracks pass**. The main metric is the share of workdays passed (Pass@1). Seven experts cross-reviewed all 56 workdays, four per workday, solved each one with the same tools the agent has, and checked the scoring against the models' actions.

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

## Explore on the website

| Page | What's there |
| :-- | :-- |
| 📊 **[Results](https://orgworld.2act.ai/#results)** | Pass rate versus cost, the full results table, and where agents fail. |
| 🏢 **[Environments](https://orgworld.2act.ai/environments/)** | The six public workdays: what each day asks for and how it is scored. |
| ▶️ **[Replays](https://orgworld.2act.ai/traces/)** | All 18 models on each public workday: tool calls, reasoning and the moment each check is met. |
| 🎮 **[Try a workday](https://orgworld.2act.ai/play/)** | Pick one of the six workdays and be the agent from 9 a.m. to 6 p.m., scored with the same checks and set beside the 18 models on that same day. |
| ✍️ **[Blog](https://orgworld.2act.ai/blog/)** | [Results in detail](https://orgworld.2act.ai/blog/results-in-detail/): per-track results, violations, scoring and quality control. |

## Release status

**Six of the 56 workdays are public** on the website. Each environment page has the day's system prompt and opening message, the starting data, the company handbook, the timeline of events, the checklist, the reference steps and replays of all 18 models. All six can also be played on the [try-a-workday page](https://orgworld.2act.ai/play/).

| Environment | Company | The workday |
| :-: | :-- | :-- |
| [103](https://orgworld.2act.ai/environments/103/) | Highland Anchor Ventures | A customer on the way out |
| [105](https://orgworld.2act.ai/environments/105/) | Kestrel Lantern Associates | An IT incident day |
| [116](https://orgworld.2act.ai/environments/116/) | Marlow Windrow Ventures | A standing desk with no vendor |
| [118](https://orgworld.2act.ai/environments/118/) | Clearwater Harbor Group | After the money is spent |
| [132](https://orgworld.2act.ai/environments/132/) | Stonebridge Beacon Co. | Two accounts on credit hold |
| [138](https://orgworld.2act.ai/environments/138/) | Ironbridge Orchard Co. | Checking who is asking |

The other 50 workdays and the evaluation code will be released in this repository later; watch it to be notified. The [paper](https://arxiv.org/abs/2612.04464) describes the full method.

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

## Contact

To plug in a model or agent framework, share real workflows or collaborate on research, write to **[orgworld@2act.ai](mailto:orgworld@2act.ai)** or follow [@SecondAct_AI](https://x.com/SecondAct_AI) on X.
