---
phase: 03-line-pricing-totals-write-guardrails
verified: 2026-03-25T08:30:00Z
status: passed
score: 12/12 must-haves verified
---

# Phase 3: Line Pricing, Totals & Write Guardrails Verification Report

**Phase Goal:** Dong chi tiet hoat dong dung gia tri nghiep vu va moi quyen sua du lieu theo state/role duoc enforce o backend.
**Verified:** 2026-03-25T08:30:00Z
**Status:** passed
**Re-verification:** No - initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| - | ----- | ------ | -------- |
| 1 | When product selected, uom_id auto-fills from product default UoM | VERIFIED | Line 62: `self.uom_id = self.product_id.uom_id or self.product_id.uom_po_id or False` |
| 2 | When product selected, price_unit auto-fills from vendor pricelist | VERIFIED | Lines 67-78: filters seller_ids by min_qty/date validity, sorts by sequence, takes first match |
| 3 | When no matching vendor price, price_unit stays at 0.0 (no error) | VERIFIED | Line 80: `else: self.price_unit = 0.0` -- no UserError raised |
| 4 | When product cleared, both uom_id and price_unit reset to False/0.0 | VERIFIED | Lines 81-83: `else:` branch resets both fields |
| 5 | Line can be created only when parent request is in 'draft' state | VERIFIED | Lines 85-90: create() checks `parent.state != 'draft'` |
| 6 | Line can be deleted only when parent request is in 'draft' state | VERIFIED | Lines 92-96: unlink() checks `rec.request_id.state != 'draft'` |
| 7 | In 'wait' state, Manager can only write 'qty_approve' on a line | VERIFIED | Lines 98-108: write() enforces has_group guard + qty_approve whitelist for wait state |
| 8 | In 'wait' state, non-Manager cannot write any line field | VERIFIED | Lines 101-103: raises UserError for non-Manager in wait state |
| 9 | In 'approved'/'cancel' state, no line modifications allowed | VERIFIED | Lines 106-107: raises UserError for non-draft states (approved/cancel) |
| 10 | In 'draft' state, normal line write access applies | VERIFIED | Line 106: `elif parent_state not in ('draft',)` -- draft passes through to super() |
| 11 | total = qty * price_unit computed correctly | VERIFIED | purchase_request.py line 112: sum(mapped('total')) traces to line.py line 56: `rec.total = rec.qty * rec.price_unit` |
| 12 | total_qty and total_amount on parent compute correctly | VERIFIED | purchase_request.py lines 109-113: `_compute_totals` sums line qty and total |

**Score:** 12/12 truths verified

### Requirements Coverage

| Requirement | Plan | Description | Status | Evidence |
| ----------- | ---- | ----------- | ------ | -------- |
| LINE-01 | 03-01 | Auto-fill uom_id on product selection | SATISFIED | `_onchange_product_id` sets uom_id from product_id.uom_id or product_id.uom_po_id |
| LINE-02 | 03-01 | Auto-fill price_unit from vendor pricelist (sequence-priority, date validity, min_qty) | SATISFIED | seller_ids.filtered(...) with min_qty/date checks, sorted('sequence')[:1] |
| LINE-03 | 03-01 | total = qty * price_unit computed on line | SATISFIED | `_compute_total` at lines 54-56 |
| LINE-04 | 03-02 | Add lines only in draft state | SATISFIED | `create()` override checks parent.state != 'draft' |
| LINE-05 | 03-02 | Delete lines only in draft state | SATISFIED | `unlink()` override checks rec.request_id.state != 'draft' |
| LINE-06 | 03-02 | In wait, Manager can only edit qty_approve | SATISFIED | `write()` enforces has_group guard + qty_approve whitelist for wait state |
| DATA-07 | 03-01 | total_qty and total_amount computed correctly | SATISFIED | `_compute_totals` on parent sums line fields |
| CONS-03 | 03-02 | Server-side enforcement (not just UI attrs) | SATISFIED | create()/write()/unlink() overrides enforce at ORM level |
| SECU-04 | 03-02 | Backend whitelist write enforcement by state/role | SATISFIED | `write()` enforces has_group check + field whitelist per state |

All 9 requirement IDs (LINE-01, LINE-02, LINE-03, LINE-04, LINE-05, LINE-06, DATA-07, CONS-03, SECU-04) from the phase are accounted for and satisfied.

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `purchase_request_custom/models/purchase_request_line.py` | Onchange for LINE-01/02, create/write/unlink for LINE-04/05/06/CONS-03/SECU-04 | VERIFIED | All required methods present: `_onchange_product_id`, `create()`, `unlink()`, `write()` |
| `purchase_request_custom/models/purchase_request.py` | _compute_totals for DATA-07 | VERIFIED | `_compute_totals` method sums total_qty and total_amount from line recordsets |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | --- | --- | ------ | ------- |
| `_onchange_product_id` | `product.product` | `self.product_id.uom_id`, `self.product_id.uom_po_id`, `self.product_id.seller_ids` | WIRED | All relations accessed via record path |
| `_onchange_product_id` | `product.supplierinfo` | `self.product_id.seller_ids` (One2many) | WIRED | seller_ids is the one2many to supplierinfo |
| `create()` | `purchase.request` | `vals.get('request_id')` browse + `.state` check | WIRED | Parent state accessed via browse |
| `write()` | `purchase.request` | `rec.request_id.state` | WIRED | Parent state accessed per record |
| `unlink()` | `purchase.request` | `rec.request_id.state` | WIRED | Parent state accessed per record |
| `write()` | `purchase_request_custom.manager` group | `has_group('purchase_request_custom.manager')` | WIRED | Group ID matches security definition in purchase_request_security.xml |
| `_compute_totals` | `purchase.request.line` | `request_line_ids.mapped('qty')`, `request_line_ids.mapped('total')` | WIRED | Parent iterates child lines to sum |
| `_compute_total` | `purchase_request.py` | Via parent `_compute_totals` calling `mapped('total')` | WIRED | Total flows from line compute to parent sum |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| -------- | ------------- | ------ | ------------------ | ------ |
| `_compute_total` | `total` | Computed from `qty * price_unit` | Yes | FLOWING |
| `_compute_totals` | `total_qty`, `total_amount` | Summed from `request_line_ids.mapped('qty')` and `mapped('total')` | Yes | FLOWING |
| `_onchange_product_id` | `price_unit` | `seller.price` from filtered/sorted `seller_ids` | Yes (when vendor price exists) | FLOWING |
| `write()` | n/a (enforcement only) | N/A | N/A | N/A |
| `create()` | n/a (enforcement only) | N/A | N/A | N/A |
| `unlink()` | n/a (enforcement only) | N/A | N/A | N/A |

### Behavioral Spot-Checks

| Behavior | Check | Result | Status |
| -------- | ----- | ------ | ------ |
| Python syntax valid | `ast.parse()` on purchase_request_line.py | No errors | PASS |
| `_compute_total` uses correct formula | Line 56: `rec.qty * rec.price_unit` | Correct | PASS |
| `_compute_totals` sums from lines | Lines 112-113: `mapped('qty')`, `mapped('total')` | Correct | PASS |
| `_onchange_product_id` uses `fields.Date.today()` | Line 64: `fields.Date.today()` | Correct -- `fields` imported at line 1 | PASS |
| `write()` iterates over self | Line 99: `for rec in self:` | Correct per-record enforcement | PASS |
| `create()` uses `@api.model` | Line 85: `@api.model` | Correct (no self at create time) | PASS |
| Error messages match plan specifics | All 5 UserError messages match 03-CONTEXT.md exact text | All match | PASS |
| Manager group ID consistent | Security XML and write() both use `purchase_request_custom.manager` | Consistent | PASS |
| ACL grants write to both groups | ir.model.access.csv rows 3-4: `perm_write=1` for user and manager | Correct | PASS |

### Anti-Patterns Found

| File | Pattern | Severity | Impact |
| ---- | ------- | -------- | ------ |
| (none) | No TODO/FIXME/placeholder comments found in line model | Info | Clean code |
| (none) | No console.log or empty return stubs found | Info | Clean code |
| (none) | No hardcoded empty data found | Info | Clean code |

### Human Verification Required

No items require human verification. All checks are deterministic code-level verification.

### Summary

**Phase 3 goal is ACHIEVED.** All 9 requirements (LINE-01, LINE-02, LINE-03, LINE-04, LINE-05, LINE-06, DATA-07, CONS-03, SECU-04) are satisfied with correct server-side enforcement. The `purchase_request_line.py` model implements:

1. **Onchange auto-fill** (PLAN 03-01): `_onchange_product_id` correctly auto-fills `uom_id` from product default UoM and `price_unit` from vendor supplierinfo using sequence-priority filtering with date validity and minimum quantity checks. Gracefully degrades to 0.0 when no vendor price exists.

2. **Write guardrails** (PLAN 03-02): Three method overrides (`create`, `write`, `unlink`) enforce at the ORM level:
   - Lines can only be created/deleted when parent request is in `draft` state
   - In `wait` state, only Manager can write (and only to `qty_approve`)
   - In `approved`/`cancel` states, no line modifications allowed
   - In `draft` state, normal write access applies

3. **Computed totals** (D-09/D-10): `total` on lines and `total_qty`/`total_amount` on parent are correctly computed via `_compute_total` and `_compute_totals`.

All enforcement is at the server-side ORM level -- bypassing the UI cannot circumvent these restrictions.

---

_Verified: 2026-03-25T08:30:00Z_
_Verifier: Claude (gsd-verifier)_
