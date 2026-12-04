# grain

Data modeling skills for coding agents. `grain` makes an agent behave like a senior data modeler: it declares the **grain** before it writes a fact table, asks which layer and shape a model belongs to (medallion, star, snowflake, vault), and records every decision so later sessions obey it.

`grain` is a methodology layer, not a tool layer. It decides the design and writes a tool-agnostic spec; dbt, SQLMesh or raw DDL are render targets.

## What's inside

Twelve skills — one router plus eleven specialists:

| Skill | Owns |
| --- | --- |
| `data-modeling` | Entry point / router: golden rules, contract check, routing |
| `modeling-intake` | Requirements elicitation; writes the project contract |
| `source-profiling` | Grounds design in real data (DuckDB profiler) |
| `approach-selection` | Kimball vs Inmon/3NF vs Data Vault 2.0 vs one big table |
| `medallion-architecture` | Bronze/silver/gold contracts and layer-skip policy |
| `dimensional-modeling` | Star schema, fact types, dimension patterns, bus matrix |
| `slowly-changing-dimensions` | History policy per attribute, SCD2 merge templates |
| `data-vault` | Hubs, links, satellites, PIT and bridge tables |
| `conventions` | Naming and keys |
| `physical-design` | Partitioning, clustering, materialization per engine |
| `model-quality` | Tests and contracts per layer; row reconciliation |
| `model-review` | Anti-pattern review: linter + reviewer subagent |

## Install (Claude Code)

```bash
/plugin marketplace add <owner>/grain
/plugin install grain@grain
```

Outside Claude Code, the `skills/` folder alone is a valid [Agent Skills](https://agentskills.io/) bundle — copy it into any compatible agent.

## How it works

1. **Ask before building, but ask little.** At most four questions per turn, each with a recommended default.
2. **Decide once.** Answers land in `.grain/contract.yaml` in your project; later sessions read it instead of asking again.
3. **Deterministic where possible.** Mechanical rules live in `skills/model-review/scripts/lint.py` and a post-edit hook; judgment calls go to a reviewer subagent with fresh context.

## Repo layout

```text
grain/
├── .claude-plugin/       # plugin + marketplace metadata
├── skills/               # the twelve skills (self-contained folders)
├── agents/               # model-reviewer subagent definition
├── hooks/                # Claude Code hooks (SessionStart, PostToolUse lint)
├── spec/                 # JSON Schemas for contract and model spec + render templates
├── examples/             # synthetic example projects (retail, saas, messy traps)
├── evals/                # claude plugin eval cases
├── tools/                # sync_shared.py, validate_skills.py, package.sh
└── .github/workflows/    # CI: lint examples, validate skills
```

## Development

```bash
uv run tools/validate_skills.py     # frontmatter + naming checks
uv run tools/sync_shared.py         # vendor spec/ files into skills
./tools/package.sh                  # zip skills for upload
```

CI runs the linter on every example's expected output and validates skill metadata on each push.

## License

Apache-2.0 — see [LICENSE](LICENSE).