<div align="center">

# <img src="assets/orgworld-logo.png" alt="" width="44" align="center" /> ORGWorld

**Benchmarking AI Agents as Collaborative Coworkers in Realistic Company Environments**

[🌐 Website](https://orgworld.2act.ai) •
[📄 Paper](https://arxiv.org/abs/2612.04464) •
[🤗 Hugging Face](https://huggingface.co/papers/2612.04464) •
[𝕏 @SecondAct_AI](https://x.com/SecondAct_AI) •
[✉️ Contact](mailto:orgworld@2act.ai)

<a href="https://orgworld.2act.ai">
  <img src="assets/orgworld-teaser.png" alt="The company assistant at 13:39 of a simulated workday: offices for Finance, Sales, HR, Marketing, Support, Operations and IT around the assistant, nine business systems below, and the assistant's activity log on the right." width="100%" />
</a>

</div>

<p align="center">
  <a href="#news">News</a> ·
  <a href="#introduction">Introduction</a> ·
  <a href="#explore-on-the-website">Explore on the Website</a> ·
  <a href="#results">Results</a> ·
  <a href="#release">Release</a> ·
  <a href="#citation">Citation</a>
</p>

## News

- **[2026-12-02]** 📄 The [ORGWorld paper](https://arxiv.org/abs/2612.04464) is on arXiv.

## Introduction

**ORGWorld** tests whether an AI agent can carry out a full day of organizational work correctly without supervision. It contains **56 simulated workdays**, each at a company with the same organizational setup. Each runs from 09:00 to 18:00 across **9 business systems**, a **29-document handbook**, and **15 simulated colleagues**, while new requests arrive, records change, and colleagues respond to what the agent does.

- **Assistance track.** Requests arrive by email, chat, and new records without stating the procedure. The agent has to find it in the handbook and carry it through dependent steps.
- **Coordination track.** The CEO assigns a cross-department project. The agent dispatches subtasks, follows up when colleagues run late or stay silent, relays results downstream, and reports back. It cannot do any subtask itself.
- **Programmatic scoring.** At 18:00, hidden checks read the records in every system for business outcomes, prohibited actions, action order, and deadlines. A workday counts as solved only if every required responsibility is done and nothing prohibited happened.

## Explore on the Website

[**orgworld.2act.ai**](https://orgworld.2act.ai) has pages for the environments, full replays of all 18 models, and a game where you play the agent for a day.

## Results

Across **18 models**, Claude Fable 5.2 solves **69.6%** of full workdays and Gemini 4 Carbon solves **55.4%**. GPT-6.2 Astra, the least expensive of the five models above 20%, solves **23.2%** at **$1.72 per workday**. Thirteen of the 18 stay below 20%.

## Release

We plan to release the full environment set, handbook, and evaluation harness.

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
