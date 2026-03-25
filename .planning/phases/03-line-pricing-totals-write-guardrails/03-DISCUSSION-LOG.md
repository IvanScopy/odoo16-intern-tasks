# Phase 3: Line Pricing, Totals & Write Guardrails - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-25
**Phase:** 03-line-pricing-totals-write-guardrails
**Areas discussed:** Vendor price lookup rule

---

## Vendor Price Lookup Rule

| Option | Description | Selected |
|--------|-------------|----------|
| First applicable (sequence priority) | Use lowest sequence supplierinfo where min_qty <= requested qty and currently effective. Simplest, matches Odoo's own purchase logic. | ✓ |
| By date (most recent effective) | Order by date_start DESC where min_qty <= requested qty. Latest contract price. | |
| By quantity threshold | Select by min_qty <= requested qty, then sequence priority. If tie, lowest sequence. | |

**User's choice:** First applicable (Recommended)
**Notes:** Simplest and aligns with Odoo's own purchase module priority handling. Sequence is the standard Odoo mechanism for vendor priority.

---

## Write Guard Strategy

Not discussed — Phase 1 established "enforce at server-side, not UI-only". SECU-04 explicitly requires ORM/API enforcement. Decision follows Phase 1 guidance.

---

## Deferred Ideas

None discussed.

---
