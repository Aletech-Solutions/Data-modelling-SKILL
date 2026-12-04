# Approach decision tree

Answer in order; stop at the first strong signal.

```text
1. Is this a serving layer for ONE narrow consumer (single dashboard, single API)?
   └─ yes → one big table (OBT) is acceptable; record why, revisit when a second consumer appears.

2. Must every historical change be reconstructible and attributable (regulatory, lineage-heavy)?
   ├─ yes, and sources are many/volatile → Data Vault 2.0 for silver; star on top for gold.
   └─ no → continue.

3. Are there many source systems with overlapping entities and frequent schema drift?
   ├─ yes → Data Vault 2.0 silver (hubs/links/sats absorb change), Kimball gold.
   └─ no → continue.

4. Is the organization enterprise-wide, integration-first, with a canonical data model mandate?
   ├─ yes → Inmon/3NF warehouse core; dimensional marts on top (this is Inmon's own answer).
   └─ no → continue.

5. Default: Kimball — medallion bronze, normalized/Kimball silver, star gold.
```

## Anti-signals (you picked wrong if you see these)

- **Star too early:** gold tables keep growing columns because "one more attribute won't hurt" — that is an OBT in denial; split the dimension.
- **Data Vault too early:** two sources, stable schemas, one BI team — DV adds hubs/links/pivot cost with no audit payoff.
- **3NF marts:** analysts write six-way joins for every dashboard — push normalization down, serve grains up.
- **OBT everywhere:** every consumer re-derives the same dedupe logic — promote it to a conformed dimension.