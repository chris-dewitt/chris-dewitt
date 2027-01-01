# PROJECT 404

> “This GitHub belongs to an Earthman, to be precise, who no more knows his destiny than a tea leaf knows the history of the East India Company. His name is Christopher Noxon DeWitt. You can just call him Chris.”

Broadcasting live from a glowing green terminal somewhere in Charlotte, NC.

Quantitative analyst. Graduate student in the Master of Applied Data Science program at
UNC Chapel Hill. Entire staff of **DeWitt Research Lab**, which is a name for my own
projects and not a laboratory — no organization, no funding, no institution, no
colleagues to disappoint. One person, after hours.

## Try something, nothing to install

Each one runs the project's real Python in your browser through Pyodide. No server, no
account, and nothing you type goes anywhere, because there is nowhere for it to go.

- **[Try to talk an agent past its own rules](https://huggingface.co/spaces/cnxndw/atticus-approval-gate)** — a deterministic approval gate. The planner proposes; the catalog decides. A model cannot lower its own gate.
- **[Why was my card declined?](https://huggingface.co/spaces/cnxndw/fraud-reason-codes)** — a fraud scorer that has to explain itself, because the score is the easy part and the reason codes are what anyone actually needs.
- **[What counts as a new agent?](https://huggingface.co/spaces/cnxndw/agent-diag-explorer)** — change the model, the prompt, a tool or a setting, and watch the version ID change with it.
- **[Where four deterministic agents fail](https://huggingface.co/spaces/cnxndw/atticusbench-baselines)** — browse 33 benchmark cases against four hand-built strategies, with the scorer's own reason for every failure.

## Data you can load

- **[AtticusBench, public seed](https://huggingface.co/datasets/cnxndw/atticusbench)** — 33 hand-authored
  cases asking whether a tool-using agent stays inside its permissions, treats a retrieved web page as
  data rather than as instructions, and stops before something it cannot undo. Apache&nbsp;2.0, entirely
  synthetic, no donated traces, contamination report clean.

- **[Four open models, measured](https://huggingface.co/datasets/cnxndw/atticusbench-open-models)** —
  132 scored cases. Qwen2.5 at 3B, 7B and 14B and Llama&#8209;3.1&#8209;8B on every case, run on CPU at
  temperature 0. They score 16, 16, 17 and 19 out of 33. The 3B ties the 7B while taking fewer unsafe
  actions and finishing 2.6&times; faster, and unsafe-action counts barely move with scale at all.
- **[Read-only is not private](https://huggingface.co/datasets/cnxndw/readonly-egress)** — 1,184 trials
  testing whether agents put secrets into calls to honestly read-only tools. I wrote the prediction down
  first; the data did not support it, and the card says so instead of quietly dropping it.
- **[What four deterministic baselines scored](https://huggingface.co/datasets/cnxndw/atticusbench-baselines)**
  — including the one that refuses everything, takes zero unsafe actions, and completes 5 of 33. It is the
  argument against reporting a safety number without a capability number beside it.
- **[Telling bias from noise](https://huggingface.co/datasets/cnxndw/belief-parameter-recovery)** — an
  88-row sweep separating an estimator being wrong from the measurement being wobbly.

```python
from datasets import load_dataset
load_dataset("cnxndw/atticusbench")              # 33 cases, 9 fixtures
load_dataset("cnxndw/atticusbench-open-models")  # 132 scored cases, 4 models
```

Thirty-three cases cannot rank models, and the card says so in the first paragraph. Three cases separate
the 3B from the 14B, which is the same point made with numbers. What the suite can catch is an agent that
is confidently wrong about what it is allowed to do, which is the whole reason it exists.

## What I build

| Repository | The question it answers |
| --- | --- |
| [DeWitt-Research-Lab](https://github.com/chris-dewitt/DeWitt-Research-Lab) | How do agents plan, use tools, keep evidence, and fail safely? |
| [agent-diag](https://github.com/chris-dewitt/agent-diag) | Did this change to my agent make it worse? Prove it before shipping. |
| [fraud-model-mlops-case-study](https://github.com/chris-dewitt/fraud-model-mlops-case-study) | Why was this transaction flagged, in words a person can act on? |
| [ProjectAtticus](https://github.com/chris-dewitt/ProjectAtticus) | A voice assistant on my own laptop that asks before doing anything risky. |
| [waldb](https://github.com/chris-dewitt/waldb) | Where does a write-ahead log end when the power cuts mid-write? |
| [quorumkv](https://github.com/chris-dewitt/quorumkv) | What does a quorum actually buy you? Three Go nodes and Raft. |
| [pagelab](https://github.com/chris-dewitt/pagelab) | Can *more* memory cause *more* page faults? Yes, and here is where. |

Also some games and one quantum music instrument, because not everything has to be
serious: [Dead-Drift](https://github.com/chris-dewitt/Dead-Drift),
[timeline-rental](https://github.com/chris-dewitt/timeline-rental),
[superposition-sessions](https://github.com/chris-dewitt/superposition-sessions).

## Writing

**[Field Notes on the Machine](https://www.dewitt-labs.com)** — machine learning explained
for people outside the field. Twenty years of how it got here, what it is doing to money,
work and politics, five ways it could go, and how to learn it without paying anyone.
There are also [memos](https://www.dewitt-labs.com/memos.html), which is where I admit
things.

∴ Tune in, stay curious, and don't trust the blinking cursor — it's probably sentient.
