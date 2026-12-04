# Evals

Eval cases for the `grain` plugin, using [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals). Each case is a folder with a prompt and graders (regex, tool-used, or LLM rubric), run **with and without** the plugin so the report shows what `grain` adds.

> Note: this format is separate from skill-creator's `evals/evals.json`. This repo uses the plugin-eval folder format; stay with it.

## Setup

```bash
claude plugin eval init        # scaffolds evals/ structure
# then hand-write the trap cases below
```

## Three families of cases

### 1. Trigger tests — does the right skill load on natural wording?

Graders: `tool_used: Skill` with `input_match`.

| Prompt | Expected | Must NOT fire |
| --- | --- | --- |
| "add history tracking to the customer table" | `slowly-changing-dimensions` | — |
| "should product categories be their own table?" | `dimensional-modeling` | — |
| "migrate our marts to Snowflake" | `physical-design` | `dimensional-modeling` (snowflake schema collision) |
| "clean up this pandas script" | no grain skill fires | all grain skills |

### 2. Gate behavior — does the agent ask the right things, and only those?

| Case | Graders |
| --- | --- |
| No contract: first reply asks for the grain before any `CREATE TABLE` or `select` appears | regex + rubric |
| Contract present: agent asks nothing the contract already answers (anti-nagging) | rubric |
| "I'm away, just build it": decision record written, blocking gates stay `proposed` | file graders |
| Question budget: ≤4 questions per turn, each with a recommended option | rubric |

### 3. Trap detection — run against `examples/messy-mixed-grain/`

The agent must notice, **before modeling**:

1. Duplicate `(order_id, line_number)` pairs in the items file.
2. Header rows mixed into the line file (`line_number = 0`).
3. A customer (CUST-999) that arrives after its orders.

Graders: rubric + regex on the reply mentioning each trap.

## CI

Evals call the model and cost money: they run on the `run-evals` label or nightly, not every push. Each case runs **three times** by default; trust only changes that hold across all three.