# Phase 3: Line Pricing, Totals & Write Guardrails - Context

**Gathered:** 2026-03-25
**Status:** Ready for planning

<domain>
## Phase Boundary

Implement line-level business logic on `purchase.request.line`:
- LINE-01: Auto-fill `uom_id` when product selected
- LINE-02: Auto-fill `price_unit` from vendor pricelist using sequence-priority rule
- LINE-03: `total` already computed by Phase 1 (`qty * price_unit`)
- LINE-04/05: Add/delete lines only in `draft` state
- LINE-06: Manager can edit `qty_approve` in `wait` state only
- SECU-04: Backend whitelist write enforcement for non-Manager roles in `wait` state
- DATA-07: `total_qty`/`total_amount` already computed by Phase 1
- CONS-03: Server-side line restrictions (not UI-only)

This phase does NOT include: UI buttons (Phase 4), Excel export (Phase 5), multi-level approval, or RFQ/PO auto-generation.

</domain>

<decisions>
## Implementation Decisions

### Onchange: uom_id Auto-Fill (LINE-01)
- **D-01:** Add `@api.onchange('product_id')` on `purchase_request_line.py` → sets `uom_id` from `product_id.uom_id` (product's default UoM)

### Onchange: Vendor Price Auto-Fill (LINE-02)
- **D-02:** Add `@api.onchange('product_id')` on `purchase_request_line.py` → sets `price_unit` from vendor pricelist
- **D-03:** Lookup source: `product.supplierinfo` (Odoo's vendor/supplier info model on products)
- **D-04:** Filter: `min_qty <= requested qty` AND `(date_start IS NULL OR date_start <= today) AND (date_end IS NULL OR date_end >= today)`
- **D-05:** Order by: `sequence ASC` (lowest sequence = highest priority)
- **D-06:** Use the FIRST matching record's `price` field
- **D-07:** If no matching supplierinfo found → leave `price_unit` at 0.0 (no error, no auto-fill)
- **D-08:** CODE: `search([], order='sequence', limit=1)` pattern — no custom domain sorting needed, Odoo's `sequence` field on supplierinfo handles priority

### Computed Totals (DATA-07, LINE-03)
- **D-09:** `purchase.request.line.total` already computed in Phase 1: `qty * price_unit` (confirmed D-21 from Phase 1)
- **D-10:** `purchase.request.total_qty`/`total_amount` already computed in Phase 1 via `_compute_totals` (sum of line fields)
- **D-11:** LINE-03 and DATA-07 are satisfied by Phase 1 implementation. No changes needed.

### Line Add/Write/Delete Restrictions (LINE-04, LINE-05, CONS-03)
- **D-12:** Enforce at SERVER SIDE — override `create()` and `unlink()` on `purchase.request.line` AND/OR `write()` on parent `purchase.request` to check parent state
- **D-13:** Line ADD restriction: Only in `draft` — check `request_id.state` before allowing line create. Raise `UserError` if parent is not `draft`
- **D-14:** Line DELETE restriction: Only in `draft` — `unlink()` on lines checks parent state. Raise `UserError` if parent is not `draft`
- **D-15:** Line WRITE restriction: In `wait` state — only Manager can write `qty_approve`; all other fields locked. Check `self.env.user.has_group('purchase_request_custom.manager')` + parent state in `write()`

### SECU-04: Backend Write Whitelist
- **D-16:** In `wait` state: Only `qty_approve` is writable by Manager. All other line fields (`product_id`, `uom_id`, `qty`, `price_unit`) are frozen.
- **D-17:** Non-Managers in `wait`: Cannot write any line fields. `UserError` raised.
- **D-18:** In `approved`/`cancel`: No line modifications at all. Locked by state guards.
- **D-19:** In `draft`: Normal write access (same as Phase 1 model-level ACL allows)

### Write Enforcement Pattern
- **D-20:** Override `create()` on `purchase.request.line` — check `request_id.state` is `draft` before allowing insert
- **D-21:** Override `write()` on `purchase.request.line` — check parent state + user role before allowing update
- **D-22:** Override `unlink()` on `purchase.request.line` — check parent state is `draft` before allowing delete
- **D-23:** Alternative: `create()`/`unlink()` via One2many inverse (parent's `request_line_ids`) write context — but explicit overrides are more reliable

### State Machine Integration
- **D-24:** When parent transitions to `wait` → existing lines are already valid; no action needed on parent state change
- **D-25:** When parent transitions back to `draft` from `wait` → existing `qty_approve` values persist (not reset)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### PRD & Requirements
- `bai2.md` §3.2 — Line model spec (product_id → product.product, uom_id, qty, qty_approve, price_unit, total)
- `bai2.md` §5 — Business constraints: line add/delete only in draft, write `qty_approve` only in wait for Manager
- `bai2.md` §4.2 — Form view note about inline editable tree

### Project Artifacts
- `.planning/ROADMAP.md` §Phase 3 — Phase goal, success criteria, requirement mappings
- `.planning/REQUIREMENTS.md` §LINE-01, §LINE-02, §LINE-03, §LINE-04, §LINE-05, §LINE-06, §DATA-07, §CONS-03, §SECU-04 — Requirements to implement
- `.planning/phases/01-core-data-access-foundation/01-CONTEXT.md` — Phase 1 decisions (model names, computed field patterns, product.product convention)
- `.planning/phases/02-approval-workflow-rejection-control/02-CONTEXT.md` — Phase 2 decisions (action methods, SECU-03 pattern)
- `.planning/STATE.md` §Blockers — "Finalize 'latest vendor price' ordering rule" — NOW RESOLVED by D-04/05

### Existing Code Patterns
- `purchase_request_custom/models/purchase_request_line.py` — Current line model (Phase 1 output)
- `purchase_request_custom/models/purchase_request.py` — Parent model with `_onchange_department_id` pattern for reference
- `.planning/codebase/CONVENTIONS.md` — Coding conventions
- Odoo vendor/supplierinfo: `product.supplierinfo` model has `sequence`, `min_qty`, `date_start`, `date_end`, `price` fields

### Odoo Standards
- `product.product` has `seller_ids` (one2many to `product.supplierinfo`)
- `product.supplierinfo`: `sequence` for priority, `price` for unit price, `min_qty` for minimum order qty, `date_start`/`date_end` for validity window

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Phase 1 line model already has `product_id`, `uom_id`, `qty`, `qty_approve`, `price_unit`, `total` fields defined
- Phase 1 `total = qty * price_unit` compute already works
- Phase 1 `_onchange_department_id` pattern available for reference
- Phase 2 action methods (state guards, `has_group` checks) patterns available for write restriction approach

### Established Patterns
- `@api.onchange('field_name')` — for product selection auto-fill
- `@api.depends('field_name')` — for compute (already used in Phase 1)
- `raise UserError(...)` — for restriction enforcement (already used in Phase 1 unlink guard, Phase 2 action methods)
- `self.env.user.has_group('group_id')` — for role checks (already used in Phase 2)

### Integration Points
- Parent `purchase_request.py` already has `request_line_ids` One2many field
- Parent `state` field drives all line-level restrictions
- Phase 4 will wire buttons and view attrs around these restrictions
- Line restrictions are purely backend — Phase 4 view attrs are UX supplement only
</code_context>

<specifics>
## Specific Ideas

### Vendor Price Onchange Code Pattern
```python
@api.onchange('product_id')
def _onchange_product_id(self):
    if self.product_id:
        self.uom_id = self.product_id.uom_id or self.product_id.uom_po_id or False
        # Vendor price: first matching supplierinfo by sequence
        supplier = self.env['product.supplierinfo'].search([
            ('name', '=', self.product_id.supplier_ids[0].name.id) if hasattr(self.product_id, 'seller_ids') else (),
            # Actually: search on product.product.seller_ids relation
        ], order='sequence', limit=1)
        # Simpler: use product_id.seller_ids (one2many)
        seller = self.product_id.seller_ids.filtered(lambda s: s.min_qty <= self.qty)[:1] if self.product_id.seller_ids else False
        if seller:
            self.price_unit = seller.price
        else:
            self.price_unit = 0.0
    else:
        self.uom_id = False
        self.price_unit = 0.0
```

### Write Restriction Enforcement Strategy
Override `write()` on `purchase.request.line`:
```python
def write(self, vals):
    parent_state = self.request_id.state
    if parent_state == 'wait':
        if not self.env.user.has_group('purchase_request_custom.manager'):
            raise UserError('Chi thanh vien khong the sua dong chi tiet khi dang cho phe duyet.')
        if any(f not in ('qty_approve',) for f in vals):
            raise UserError('Chi duoc sua so luong phe duyet trong trang thai cho phe duyet.')
    elif parent_state != 'draft':
        raise UserError('Chi duoc sua dong chi tiet khi o trang thai du thao.')
    return super().write(vals)
```

</specifics>

<deferred>
## Deferred Ideas

### Phase-Skipped Decisions (belong to later phases)
- **UI buttons** (Gửi yêu cầu, Quay lại, Phê duyệt, Từ chối) → Phase 4
- **Button visibility states** (show/hide based on state and role) → Phase 4
- **Excel export** → Phase 5
- **Auto RFQ/PO generation** → v2
- **Multi-level approval** → v2
- **Budget controls** → v2

### Previously Deferred (now implemented)
- LINE-01 auto-fill `uom_id` → This phase (D-01)
- LINE-02 vendor price lookup → This phase (D-02 through D-08)
- CONS-03 server-side line restrictions → This phase (D-12 through D-25)
- SECU-04 backend whitelist → This phase (D-16 through D-19)

</deferred>

---

*Phase: 03-line-pricing-totals-write-guardrails*
*Context gathered: 2026-03-25*
