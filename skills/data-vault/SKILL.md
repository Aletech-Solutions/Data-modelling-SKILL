---
name: data-vault
description: Designs Data Vault 2.0 models — hubs (business keys), links (relationships), satellites (attributes over time), plus PIT (point-in-time) and bridge tables; covers raw vs business vault split. Use when the contract sets silver_style to data-vault, when sources are many/volatile with audit requirements, or when the user asks about hubs, links, satellites or Data Vault.
---

# data-vault

Data Vault 2.0 absorbs change: hubs carry business keys, links carry relationships, satellites carry attributes over time. It is a silver-layer style — gold stays dimensional (star) on top. `approach-selection` decides when; this skill implements.

## Step 1 — Confirm the style applies

- Contract `architecture.silver_style: data-vault` → proceed silently.
- No contract or `normalized` → this skill fires only when the user explicitly asks for Data Vault; otherwise hand back to `approach-selection`.

## Step 2 — Model the vault

Read `references/hubs-links-sats.md` for construction rules; summary:

- **Hub:** one per business entity (Customer, Product, Order). Columns: business key + hash key + load metadata. Append-only, never updated.
- **Link:** one per business relationship (Customer places Order). Columns: FK hash keys to the hubs + load metadata. No attributes on links (attributes go to satellites).
- **Satellite:** one per hub or link, holding its attributes with validity windows (SCD2-style by construction). Split satellites by change rate — a fast-changing attribute set gets its own satellite so slow ones are not rewritten daily.

## Step 3 — Hashing and keys

`references/hashing.md`: hash algorithm from the contract (`keys.hash_algo`, default md5), deterministic input ordering, null handling declared. Business keys are never transformed before hashing (no trim/lower unless the source guarantees it — then record it).

## Step 4 — PIT and bridges

`references/pit-and-bridge.md`: point-in-time tables pre-join links/satellites so facts get "as of" attributes without scanning satellite history; bridge tables resolve many-to-many with declared fan-out policy (measure-preserving vs allocating — same rules as `dimensional-modeling/references/bridges-and-hierarchies.md`).

## Step 5 — Raw vault vs business vault

- **Raw vault:** hubs/links/sats exactly as sourced — the auditable silver.
- **Business vault:** derived, curated views/tables for consumers (often the PIT + bridge layer or a conformed-dimension build step). Keep them separate; business logic never lands in raw vault tables.

## Rules

- Every satellite attribute has an SCD2 validity window by construction `[SC001]` — that is the vault's answer to "history is a decision".
- Hubs and links are append-only; corrections land as new satellite rows, never updates.
- Gold still reads through conformed dimensions built from the business vault, never raw vault directly (layer rules LY001/LY002 still apply).