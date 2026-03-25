---
phase: 01-core-data-access-foundation
plan: "01"
subsystem: purchase_request_custom
tags: [purchase, models, sequence, defaults, onchange, compute, delete-guard]
dependency_graph:
  requires: []
  provides: [purchase_request_custom.skeleton, purchase_request.model, purchase_request_line.model, ir_sequence_pr]
  affects: [purchase_request_custom.security, purchase_request_custom.workflow]
tech_stack:
  added: [Python (Odoo models), XML (ir.sequence data)]
  patterns: [ORM model, computed fields, onchange, sequence auto-generation, delete guard]
key_files:
  created:
    - purchase_request_custom/__init__.py
    - purchase_request_custom/__manifest__.py
    - purchase_request_custom/models/__init__.py
    - purchase_request_custom/models/purchase_request.py
    - purchase_request_custom/models/purchase_request_line.py
    - purchase_request_custom/data/ir_sequence_pr.xml
decisions:
  - Model technical names follow dotted format: purchase.request, purchase.request.line
  - Sequence code=purchase_request_seq, prefix=PR, padding=5 for PR00001 format
  - product_id uses product.product (not product.template) per Odoo purchase convention
  - Delete guard raises UserError with exact message from PRD
  - Approver resolved via department_id.manager_id.user_id onchange
metrics:
  duration_seconds: 116
  completed: "2026-03-25"
  tasks_completed: 3
  files_created: 6
---

# Phase 1 Plan 1: Module Skeleton and Core Models Summary

## One-liner

Created complete `purchase_request_custom` module skeleton with `purchase.request` and `purchase.request.line` models, auto-generated PR codes via ir.sequence, department-to-approver onchange, computed totals, and draft-only delete guard.

## What Was Built

### Task 1: Module Skeleton (commit 23bd42f)

Created the module directory structure with all bootstrap files:

- `purchase_request_custom/__init__.py` - imports models package
- `purchase_request_custom/__manifest__.py` - declares module with depends on `purchase`, `hr`, `product`, `base`; data files include `data/ir_sequence_pr.xml` and `security/ir.model.access.csv` (placeholder)
- `purchase_request_custom/models/__init__.py` - imports `purchase_request` and `purchase_request_line`
- `purchase_request_custom/data/ir_sequence_pr.xml` - ir.sequence with code=`purchase_request_seq`, prefix=`PR`, padding=`5`, company_id=False (global)
- `purchase_request_custom/security/` - empty directory placeholder (ACL deferred to plan 01-02)

### Task 2: purchase.request Model (commit 4958f8f)

Created `purchase_request_custom/models/purchase_request.py` with:

- **Fields**: name (readonly, sequence-generated), department_id (required, default from user.employee), request_id (required, default=env.user), approver_id (auto via onchange), date (required, default=today), date_approve, description, state (selection: draft/wait/approved/cancel), request_line_ids (One2many), total_qty, total_amount (computed)
- **create()**: auto-generates PR code via `next_by_code('purchase_request_seq')` when name is default 'Moi'
- **_onchange_department_id()**: sets approver_id from `department_id.manager_id.user_id`, clears if no manager
- **_compute_totals()**: sums line qty and total amounts with `store=True`
- **unlink()**: raises UserError "Ban khong duoc phep xoa o trang thai khac du thao." when state != 'draft'

### Task 3: purchase.request.line Model (commit c1728b2)

Created `purchase_request_custom/models/purchase_request_line.py` with:

- **Fields**: request_id (Many2one, cascade delete), product_id (Many2one to product.product, required), uom_id (Many2one to uom.uom, required), qty (default=1.0), qty_approve (default=0.0), price_unit (default=0.0), total (computed: qty * price_unit, store=True)
- **_compute_total()**: computes `total = qty * price_unit` with `store=True` and `@api.depends('qty', 'price_unit')`

## Acceptance Criteria Status

| Criterion | Status |
|-----------|--------|
| `purchase_request_custom/__init__.py` contains `from . import models` | PASS |
| `__manifest__.py` depends: `['purchase', 'hr', 'product', 'base']` | PASS |
| `__manifest__.py` data contains sequence and ACL stubs | PASS |
| `models/__init__.py` imports purchase_request and purchase_request_line | PASS |
| ir.sequence: code=purchase_request_seq, prefix=PR, padding=5 | PASS |
| `purchase.request` model `_name = 'purchase.request'` | PASS |
| create() uses `next_by_code('purchase_request_seq')` | PASS |
| `_onchange_department_id` sets approver_id from manager.user_id | PASS |
| `_compute_totals` with @api.depends on line qty/total | PASS |
| state selection: draft, wait, approved, cancel with default='draft' | PASS |
| request_id default: `self.env.user` | PASS |
| date default: `fields.Date.today()` | PASS |
| department_id default: `self.env.user.employee_ids[:1].department_id` | PASS |
| unlink() raises UserError with exact PRD message | PASS |
| request_line_ids is One2many to `purchase.request.line` | PASS |
| `purchase.request.line` model `_name = 'purchase.request.line'` | PASS |
| product_id is Many2one to `product.product` | PASS |
| uom_id is Many2one to `uom.uom` and required | PASS |
| total compute with `@api.depends('qty', 'price_unit')` and store=True | PASS |
| `_compute_total` sets `rec.total = rec.qty * rec.price_unit` | PASS |
| qty_approve has `default=0.0` | PASS |
| request_id has `ondelete='cascade'` | PASS |

## Deviations from Plan

None - plan executed exactly as written.

## Requirements Progress

| Requirement | Covered by | Status |
|-------------|-----------|--------|
| DATA-01 (purchase.request model) | Task 2 | DONE |
| DATA-02 (purchase.request.line model) | Task 3 | DONE |
| DATA-04 (sequence PRxxxxx) | Task 1 + Task 2 | DONE |
| DATA-05 (defaults request_id/date/department) | Task 2 | DONE |
| DATA-06 (approver_id auto from department) | Task 2 | DONE |
| FLOW-01 (default state draft) | Task 2 | DONE |
| CONS-01 (delete only draft) | Task 2 | DONE |
| CONS-02 (UserError message) | Task 2 | DONE |

Note: DATA-07 (total_qty/total_amount compute) was covered in Task 2 but is technically Phase 3 per REQUIREMENTS.md traceability. No structural changes needed in Phase 3.

## Files Created

```
purchase_request_custom/
  __init__.py
  __manifest__.py
  models/
    __init__.py
    purchase_request.py      (105 lines)
    purchase_request_line.py  (55 lines)
  data/
    ir_sequence_pr.xml
  security/                  (empty placeholder)
```

## Self-Check: PASSED

- All 6 files created at correct paths
- All 3 commits verified in git log
- All acceptance criteria checks passed via grep
- No stubs or placeholders that block plan goals
