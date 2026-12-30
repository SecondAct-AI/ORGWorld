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
@article{ma2026orgworld,
  title={ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments},
  author={Ma, Yingpeng and Leng, Yifei and Huang, Yixin and Chen, Yurun and Song, Chiyu and Liu, Shudong and Zhao, Jianing and Shi, Pu and Yang, Xinyi and Li, Yafu and Yan, Jianhao and Luo, Yun and Kong, Dehan and Wong, Derek F.},
  journal={arXiv preprint arXiv:2612.04464},
  year={2026}
}
```

Ma, Y., Leng, Y., Huang, Y., Chen, Y., Song, C., Liu, S., Zhao, J., Shi, P., Yang, X., Li, Y., Yan, J., Luo, Y., Kong, D., & Wong, D. F. (2026). ORGWorld: Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments. *arXiv preprint arXiv:2612.04464*.

## License

ORGWorld is licensed under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/); the full text is in
[`LICENSE`](LICENSE). Attribution: "ORGWorld" by Yingpeng Ma et al., [arXiv:2612.04464](https://arxiv.org/abs/2612.04464).

Parts of `orgworld/systems/` come from AutomationBench, Copyright (c) 2026 Zapier, Inc., under the MIT License, which
the ORGWorld license does not replace. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Contact

To plug in a model or agent framework, share real workflows or collaborate on research, write to **[orgworld@2act.ai](mailto:orgworld@2act.ai)** or follow [@SecondAct_AI](https://x.com/SecondAct_AI) on X.
