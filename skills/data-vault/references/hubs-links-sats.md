# Hubs, links, satellites

## Hub

One per **business entity** — a thing the business talks about independently (Customer, Product, Account). Not per source system: two sources describing customers feed ONE customer hub.

```sql
CREATE TABLE hub_customer (
    hash_key        VARCHAR NOT NULL,   -- hash of the business key
    customer_id     VARCHAR NOT NULL,   -- the raw business key, kept for readability
    loaded_at       TIMESTAMP NOT NULL,
    source_system   VARCHAR NOT NULL,
    PRIMARY KEY (hash_key)
);
```

- Append-only. A new business key inserts a row; an existing key never updates.
- One hub per entity across the whole vault — no per-source hubs.

## Link

One per **business relationship** between two or more hubs (Customer places Order, Account holds Policy).

```sql
CREATE TABLE link_customer_order (
    hash_key        VARCHAR NOT NULL,   -- hash of the combination of FK hash keys
    customer_hk     VARCHAR NOT NULL,
    order_hk        VARCHAR NOT NULL,
    loaded_at       TIMESTAMP NOT NULL,
    source_system   VARCHAR NOT NULL,
    PRIMARY KEY (hash_key)
);
```

- No attributes on a link. Attributes ABOUT the relationship (role, status, quantity) go to a **link satellite**.
- Multiple relationships between the same hubs get separate links (or one link with a discriminator — declare which).

## Satellite

One per hub or link, holding its **attributes over time** — SCD2 by construction:

```sql
CREATE TABLE sat_customer_details (
    customer_hk     VARCHAR NOT NULL,
    loaded_at       TIMESTAMP NOT NULL,
    hash_diff       VARCHAR NOT NULL,   -- hash of this satellite's tracked attributes
    email           VARCHAR,
    city            VARCHAR,
    segment         VARCHAR,
    valid_from      TIMESTAMP NOT NULL,
    valid_to        TIMESTAMP NOT NULL,
    is_current      BOOLEAN NOT NULL,
    PRIMARY KEY (customer_hk, loaded_at)
);
```

- **Split by change rate:** attributes that change together and at similar frequency share a satellite. A daily-changing `last_login_at` does not belong with a yearly-changing `segment`.
- `hash_diff` lets loads skip unchanged rows cheaply.
- Validity windows follow the SCD2 conventions (`slowly-changing-dimensions/references/scd-types.md`).

## Construction order

1. List entities → hubs. 2. List relationships → links. 3. Group attributes by hub/link and change rate → satellites. 4. Every satellite gets validity columns; every hub/link gets load metadata.