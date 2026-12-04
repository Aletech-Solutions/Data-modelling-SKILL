# Decision gates

A gate is a question the agent must resolve before it writes a model. Gates turn "respect and ask" into something testable.

## Resolution order, every time

1. The contract or an existing spec answers it → use the answer silently.
2. The user is present → ask, batched (max four per turn), recommended option first.
3. The user is away → take the default, log it in the session's decision record, flag it in the output.
4. Blocking gates have no default → an unattended agent writes the spec with `status: proposed` and generates no SQL.

## Gate table

| Gate | Question | Blocking | Default when unattended | Owner |
| --- | --- | --- | --- | --- |
| Grain | "One row per ___ per ___" in one sentence | Yes | None; profiling may propose one | `dimensional-modeling` |
| Business definition | What does "active customer", "revenue", "churned" mean here? | Yes | None; never invented | `modeling-intake` |
| Layer | Which layer holds this model, and what may it read? | No | Inferred from path or prefix, else silver | `medallion-architecture` |
| Measures | Additive, semi-additive or non-additive, per measure | No | Inferred from type: amounts additive, balances semi-additive, ratios and prices non-additive | `dimensional-modeling` |
| Shape | Star, snowflake, or one big table for serving? | No | Star; snowflake only with a listed justification | `dimensional-modeling` |
| History | Which attributes keep history, and with which SCD type? | No | Contract's `default_scd`, else Type 1 | `slowly-changing-dimensions` |
| Conformance | Does this dimension already exist in the bus matrix? | No | Reuse when listed; never fork a conformed dimension | `dimensional-modeling` |
| Keys | Surrogate strategy and natural key | No | Contract value, else deterministic hash key | `conventions` |
| Late data | How are late facts and early-arriving facts for unknown members handled? | No | Inferred member row plus unknown key `-1` | `slowly-changing-dimensions` |
| Consumer | BI tool, ML features, reverse ETL or API? | No | BI | `modeling-intake` |
| Engine and tool | Which warehouse and transform tool? | No | Detected from repo (`dbt_project.yml`, SQLMesh config), else asked once | `modeling-intake` |

## Question budget

At most **four questions per turn**, each with a recommended default so the user can answer with one click. Batch related gates into one card; never ask a question the contract already answers.