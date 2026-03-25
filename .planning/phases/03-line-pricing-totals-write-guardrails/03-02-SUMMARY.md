# Plan 03-02 Summary: Write Guardrails

**Plan:** 03-02
**Phase:** 03-line-pricing-totals-write-guardrails
**Status:** ✓ Complete
**Completed:** 2026-03-25

## What was delivered

Added three method overrides to `purchase_request_line.py`:

### `create()` — LINE-04
- Decorator: `@api.model` (class method, no self record)
- Blocks line creation when `parent.request.state != 'draft'`
- Error: `Chi co the them dong chi tiet khi o trang thai du thao.`

### `unlink()` — LINE-05
- Iterates over `self` (recordset)
- Blocks line deletion when `rec.request_id.state != 'draft'`
- Error: `Chi co the xoa dong chi tiet khi o trang thai du thao.`

### `write()` — LINE-06, SECU-04, CONS-03
- Iterates over `self` (recordset)
- `wait` state + non-Manager: raises `Chi thanh vien khong the sua dong chi tiet khi dang cho phe duyet.`
- `wait` state + Manager + non-qty_approve field: raises `Chi duoc sua so luong phe duyet trong trang thai cho phe duyet.`
- `approved`/`cancel` state: raises `Chi duoc sua dong chi tiet khi o trang thai du thao.`
- `draft` state: passes through to `super().write()` (no restriction)

### Key files modified
- `purchase_request_custom/models/purchase_request_line.py` (+26 lines)

## Acceptance criteria met

| Criterion | Status |
|-----------|--------|
| `UserError` imported from `odoo.exceptions` | ✓ |
| `create()` with `@api.model`, checks `parent.state != 'draft'` | ✓ |
| `unlink()` iterates self, checks `rec.request_id.state != 'draft'` | ✓ |
| `write()` iterates self, enforces wait/Manager/qty_approve restriction | ✓ |
| `approved`/`cancel` blocks all writes | ✓ |
| Exact error messages match 03-CONTEXT.md specifics | ✓ |
| All existing code preserved | ✓ |
| Python syntax valid | ✓ |

## Requirements covered
- LINE-04 (add lines only in draft) — ✓
- LINE-05 (delete lines only in draft) — ✓
- LINE-06 (Manager-only qty_approve in wait) — ✓
- CONS-03 (server-side enforcement) — ✓
- SECU-04 (backend whitelist enforcement) — ✓

## Commits
- `868772b`: feat(03-02): add create/write/unlink overrides with state and role guards
