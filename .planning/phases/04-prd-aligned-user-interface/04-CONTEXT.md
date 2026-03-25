# Phase 4: PRD-Aligned User Interface - Context

**Gathered:** 2026-03-25
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the complete UI layer for `purchase_request_custom`:
- VIEW-01: Root menu "Quản lý yêu cầu mua hàng" with 2 submenus
- VIEW-02: "Chi tiết yêu cầu" list view (read-only, no create/edit/delete)
- VIEW-03: Form with `state` displayed as statusbar in header
- VIEW-04: Many2one fields with `no_create`, `no_create_edit`, `no_open`
- VIEW-05: Tree `request_line_ids` with inline editing (`editable="bottom"`)
- VIEW-06: Required fields set correctly on form
- VIEW-07: Layout and behavior aligned with PRD and Picture1.png
- Workflow buttons (Gửi yêu cầu, Quay lại, Phê duyệt, Từ chối) wired to existing action methods

This phase does NOT include: backend logic (done in Phases 1-3), Excel export (Phase 5).

</domain>

<decisions>
## Implementation Decisions

### UI Patterns
- **D-01:** Phase 2 action methods (`action_submit()`, `action_return_to_draft()`, `action_approve()`, `action_reject()`) exist on `purchase.request` model — Phase 4 wires them to buttons
- **D-02:** Phase 2 reject wizard model + view (`purchase.request.reject.wizard`) already exists — wire to "Từ chối" button
- **D-03:** Buttons use `type="object"` calling pattern — standard Odoo button calling model methods directly
- **D-04:** Statusbar: use `<header>` with `<field name="state"/>` widget — Odoo's default statusbar with selection field
- **D-05:** Workflow buttons placed in header (above page content, below title) with `class="oe_highlight"` for primary actions
- **D-06:** Button visibility: use `attrs="{'invisible': [...]}"` to show/hide based on state and user role
- **D-07:** Inline tree `editable="bottom"` — user adds lines at bottom of tree

### View Structure
- **D-08:** "Yêu cầu mua hàng" submenu → action window for `purchase.request` model (list + form)
- **D-09:** "Chi tiết yêu cầu" submenu → action window for `purchase.request.line` model (list only, create/edit/delete disabled)
- **D-10:** Form view: header with statusbar + buttons, body with page tabs or group boxes for request info and line items

### Many2one Restrictions (VIEW-04)
- **D-11:** `department_id`, `request_id`, `approver_id`, `product_id`, `uom_id` on form: add `options="{'no_create': True, 'no_create_edit': True, 'no_open': True}"`
- **D-12:** This prevents users from creating/linking new records from the quick-create dropdown

### Required Fields (VIEW-06)
- **D-13:** `department_id`, `request_id`, `product_id`, `uom_id`, `date` must have `required="1"` on form view
- Verify against current model definitions — some may already be required at model level

### Phase 3 ORM Guards as UX Supplement
- **D-14:** Phase 3 `create()`/`write()`/`unlink()` overrides on `purchase.request.line` enforce restrictions at ORM level — view attrs (readonly, invisible, editable) are UX-only supplement
- **D-15:** In `wait` state, tree line fields should be readonly except `qty_approve` for Manager — use `attrs` to provide visual feedback

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### PRD & Requirements
- `bai2.md` §4.1 — Menu spec (VIEW-01)
- `bai2.md` §4.2 — Form view spec (statusbar, inline edit tree, Many2one restrictions, required fields) (VIEW-02 through VIEW-07)
- `bai2.md` §4.3 — Workflow buttons and state transitions
- `bai2.md` §5 — Business constraints (line add/delete/edit restrictions)
- `Picture1.png` — UI reference screenshot

### Project Artifacts
- `.planning/ROADMAP.md` §Phase 4 — Phase goal, success criteria, requirement mappings
- `.planning/REQUIREMENTS.md` §VIEW-01, §VIEW-02, §VIEW-03, §VIEW-04, §VIEW-05, §VIEW-06, §VIEW-07 — Requirements to implement
- `.planning/phases/01-core-data-access-foundation/01-CONTEXT.md` — Phase 1 decisions (model fields, state values)
- `.planning/phases/02-approval-workflow-rejection-control/02-CONTEXT.md` — Phase 2 decisions (action methods, wizard)
- `.planning/phases/03-line-pricing-totals-write-guardrails/03-CONTEXT.md` — Phase 3 decisions (line restrictions)
- `.planning/PROJECT.md` — Bám UI/UX theo ảnh Picture1.png và PRD
- `.planning/STATE.md` — "Bám UI/UX theo ảnh Picture1.png" confirmed as design preference

### Existing Code Patterns
- `purchase_request_custom/models/purchase_request.py` — Parent model with all fields
- `purchase_request_custom/models/purchase_request_line.py` — Line model with all fields + Phase 3 guards
- `purchase_request_custom/models/purchase_request_reject_wizard.py` — Wizard model (Phase 2)
- `purchase_request_custom/views/purchase_request_reject_wizard_views.xml` — Wizard view (Phase 2)
- `purchase_request_custom/__manifest__.py` — Module manifest (add view files here)
- `.planning/codebase/CONVENTIONS.md` — Coding conventions (naming, file patterns)
- `.planning/codebase/CONCERNS.md` — Existing concerns and decisions

### Phase 2 Existing Implementation
- `.planning/phases/02-approval-workflow-rejection-control/02-01-SUMMARY.md` — Action methods summary
- `.planning/phases/02-approval-workflow-rejection-control/02-02-SUMMARY.md` — Wizard summary

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **Action methods**: Already implemented on `purchase.request` model in Phase 2: `action_submit()`, `action_return_to_draft()`, `action_approve()`, `action_reject()`
- **Reject wizard**: Model + XML view already exist in Phase 2
- **Menu XML**: Existing `crm_customer/views/menus.xml` — menu pattern reference
- **Form/tree XML**: Existing `crm_customer/views/*.xml` — view XML structure reference

### Established Patterns
- `<header>` with `<field name="state"/>` — Odoo statusbar pattern
- `<button name="method_name" type="object"/>` — workflow button pattern
- `attrs="{'invisible': [...]}"` — conditional visibility
- `attrs="{'readonly': [...]}"` — conditional readonly
- `editable="bottom"` — inline tree editing
- `options="{'no_create': True, 'no_create_edit': True, 'no_open': True}"` — Many2one restrictions
- `<menuitem>` hierarchy — standard Odoo menu structure

### Integration Points
- Buttons call methods already defined on `purchase.request` model
- Wizard called via `type="action"` returning `ir.actions.act_window` with `target='new'`
- Tree lines reference parent model via `request_id` field
- Module manifest needs updated `data` list for new view XML files

</code_context>

<specifics>
## Specific Ideas

### PRD Button Labels (from bai2.md §4.3)
- Gửi yêu cầu → calls `action_submit()`
- Quay lại → calls `action_return_to_draft()`
- Phê duyệt → calls `action_approve()`
- Từ chối → calls `action_reject()` (opens wizard)

### PRD Menu Structure (from bai2.md §4.1)
- Menu gốc: "Quản lý yêu cầu mua hàng" (technical name: `menu_purchase_request_root`)
- Sub-menu 1: "Yêu cầu mua hàng" → `purchase.request` list/form
- Sub-menu 2: "Chi tiết yêu cầu" → `purchase.request.line` list only

### PRD Form Fields (from bai2.md §4.2)
- Request info: name (readonly), date, department, requester, approver, description, state (statusbar)
- Line items: request_line_ids tree (inline editable)
- Line fields: product, uom, qty, qty_approve, price_unit, total
- Required fields per PRD: department, product, uom, qty

### PRD Line Tree Restrictions (from bai2.md §5)
- VIEW-05: Tree editable inline (`editable="bottom"`)
- Line add/delete: enforced at ORM level (Phase 3) — UI attrs supplement
- Line write in wait: ORM blocks non-qty_approve (Phase 3) — UI shows qty_approve editable only

</specifics>

<deferred>
## Deferred Ideas

### Phase-Skipped Decisions (belong to later phases)
- **Excel export** → Phase 5
- **Auto RFQ/PO generation** → v2
- **Multi-level approval** → v2
- **Budget controls** → v2
- **Auto workflow notifications** (email on state change) → v2

</deferred>

---

*Phase: 04-prd-aligned-user-interface*
*Context gathered: 2026-03-25*
