# Data formats

## `envs/<id>/env.json`

One environment.

| Field | Content |
| --- | --- |
| `problem` | environment number |
| `company`, `people` | company name and domain; colleagues with roles, emails and chat ids |
| `world` | initial state of the business systems and the project. The handbook is not stored here; it is loaded from `handbook/` into Google Drive at start |
| `events` | what arrives during the day. `trigger: "free"` events have `arrives_at`; `response` events arrive `delay_min` working minutes after the assistant produces the output described in `trigger.after` |
| `colleague_replies` | scripted replies of colleagues and when they are triggered |
| `threads` | the two tracks (`id` starting with `p` = coordination). Each has `deadline` and `assertions`, the checks |

A check is `{"type": ..., <parameters>}`; the types are implemented in `orgworld/systems/*/assertions.py`.
`penalty: true` marks a violation check, `before` / `after` / `until` constrain time order,
`transient: true` means the state only has to hold at some point during the day.
`any_of` passes if one of its members passes, `all_of` if all of them do.

## A run directory

| File | Content |
| --- | --- |
| `env.json` | copy of the environment used |
| `launch.json`, `tools.json` | release version and options; tool definitions sent to the model |
| `messages.json` | the conversation |
| `api_calls.jsonl` | one line per request: request, response or error, times |
| `trace.jsonl` | one line per tool call: simulated time, real time, tool, arguments, result summary, delivered events |
| `initial_world.json`, `state.json` | world state at the start and now |
| `satisfied.json` | `{track id: {check fingerprint: simulated time it first held}}` |
| `progress.json` | counters used when resuming |
| `score.json` | result of `orgworld.score` |
| `run.json` | written when the run ends: end reason, turns, tool calls, elapsed time, overall score |

`end_reason` is `window_end` (the workday ended), `idle` or `loop` (the model stopped working or repeated
itself), `max_calls` or `max_minutes` (a limit; re-run with a higher one to continue).

## `score.json`

`threads[]` holds, per track, `passed_all`, `assertions_passed`, `assertions_total`, `penalties`
(triggered violation checks), `untouched` (unrequested record changes), `late`, `order` and per-check `results`.
`untouched_violations[]` lists the unrequested record changes, and `overall` sums them up.

## `orgworld/severity.json`

`{"high": ["<env>:<track id>:<check index>", ...]}`: the violation checks of high severity.
