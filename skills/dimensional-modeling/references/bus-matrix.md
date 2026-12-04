# Bus matrix

The bus matrix (`.grain/bus-matrix.yaml` in the user's project) is the roadmap: business processes down the side, conformed dimensions across the top. It answers "does this dimension already exist?" before a new `dim_*` is born `[CF001]`.

## Format

```yaml
version: 1
processes:
  - name: order_fulfillment
    facts: [fct_order_line]
    dimensions: [dim_date, dim_customer, dim_product, dim_store]
  - name: subscription_billing
    facts: [fct_subscription_event]
    dimensions: [dim_date, dim_customer, dim_plan]
conformed_dimensions:
  dim_date: {grain: "one row per calendar day", owner: platform}
  dim_customer: {grain: "one row per customer (SCD2)", owner: crm-team}
```

## How to use it

1. **Before creating any dimension**, look it up. Listed → reuse the existing table; never fork `[CF001]`.
2. **New process?** Add a row; mark which existing dimensions it reuses and which new ones it needs. Each new dimension is a conformance decision — record it.
3. **New dimension?** Add it to `conformed_dimensions` with its grain and owner, then list it under every process that uses it.
4. **Conflicting definitions** of the "same" dimension across processes (two teams' "active customer") are a business-definition gate failure — resolve in intake or mark `proposed`; never silently pick one.

## When the matrix is empty

The first dimension registered starts it. `dimensional-modeling` registers dimensions as it designs them (the example session does exactly this for `dim_customer`); the router keeps the file updated so later sessions inherit conformance for free.