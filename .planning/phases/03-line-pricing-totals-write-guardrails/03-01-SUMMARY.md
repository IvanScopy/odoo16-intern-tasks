---
phase: 03-line-pricing-totals-write-guardrails
plan: "01"
subsystem: business-logic
tags: [odoo, onchange, vendor-pricelist, supplierinfo, line-model]

# Dependency graph
requires:
  - phase: 01-core-data-access-foundation
    provides: purchase.request.line model with product_id, uom_id, qty, price_unit fields
provides:
  - Auto-fill uom_id from product default UoM when product selected
  - Auto-fill price_unit from vendor supplierinfo with sequence-priority filtering
  - Reset uom_id and price_unit when product is cleared
affects:
  - 03-line-pricing-totals-write-guardrails (phase, plan 02 - write guardrails)
  - 04-prd-aligned-user-interface

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "@api.onchange for auto-fill on Many2one field selection"
    - "product.supplierinfo filtered by min_qty, date_start, date_end with sequence priority"
    - "filtered/sorted recordset pattern for vendor price lookup"

key-files:
  created: []
  modified:
    - purchase_request_custom/models/purchase_request_line.py

key-decisions:
  - "Auto-fill uom_id from product.uom_id, fallback to product.uom_po_id (purchase UoM), then False"
  - "Vendor price lookup via product.seller_ids (one2many to product.supplierinfo)"
  - "Filter valid_sellers by min_qty <= qty, date_start <= today, date_end >= today"
  - "Sort by sequence ASC (lowest = highest priority), take first match"
  - "If no matching seller, price_unit = 0.0 (no error per D-07)"
  - "When product cleared, uom_id = False, price_unit = 0.0"

patterns-established:
  - "Pattern: @api.onchange('product_id') for auto-fill on selection"
  - "Pattern: filtered/sorted on one2many recordset for priority-based lookup"
  - "Pattern: graceful degradation (0.0 instead of error) when no match found"

requirements-completed: [LINE-01, LINE-02]

# Metrics
duration: 0 min
completed: 2026-03-25T04:01:57Z
---

# Phase 03 Plan 01: Line Pricing Onchange Summary

**Auto-fill uom_id and price_unit on product selection via @api.onchange, using vendor supplierinfo with sequence-priority filtering**

## Performance

- **Duration:** 0 min (42 seconds)
- **Started:** 2026-03-25T04:01:15Z
- **Completed:** 2026-03-25T04:01:57Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments

- Added `_onchange_product_id` method on `purchase.request.line` that triggers when a user selects a product
- Auto-fills `uom_id` from the product's default UoM (falls back to purchase UoM, then False)
- Auto-fills `price_unit` from the highest-priority vendor supplierinfo entry filtered by minimum quantity and date validity
- Gracefully resets both fields when the product is cleared
- No errors raised if no vendor price matches -- price_unit stays at 0.0

## Task Commits

Each task was committed atomically:

1. **Task 1: Add _onchange_product_id method with uom_id and price_unit auto-fill** - `f88a42c` (feat)

**Plan metadata commit:** (part of STATE.md update below)

## Files Created/Modified

- `purchase_request_custom/models/purchase_request_line.py` - Added `_onchange_product_id` method after `_compute_total`, implementing LINE-01 and LINE-02

## Decisions Made

- **Auto-fill UoM source:** `product_id.uom_id` (default) with fallback to `product_id.uom_po_id` (purchase UoM), then `False` if neither exists
- **Vendor price source:** `product_id.seller_ids` (one2many to `product.supplierinfo`) -- no separate search needed, uses the relation directly
- **Filtering logic:** `min_qty <= qty`, `date_start` (if set) must be <= today, `date_end` (if set) must be >= today
- **Priority rule:** Sort by `sequence` ASC (lowest = highest priority), take first match via `sorted('sequence', reverse=False)[:1]`
- **No-match behavior:** Set `price_unit = 0.0` silently -- no UserError, no ValidationError (per D-07)
- **Product cleared behavior:** Set `uom_id = False`, `price_unit = 0.0`

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan 03-01 is complete. Plan 03-02 will add server-side write guardrails on the line model (create/write/unlink overrides) for draft/wait state restrictions.

---
*Phase: 03-line-pricing-totals-write-guardrails*
*Completed: 2026-03-25*
