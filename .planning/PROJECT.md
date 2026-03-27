# Module Quản lý Yêu cầu Mua hàng (Odoo 16)

## What This Is

Đây là dự án triển khai module `purchase_request_custom` trên Odoo 16 để quản lý quy trình Yêu cầu mua hàng nội bộ từ tạo phiếu, phê duyệt, từ chối đến xuất dữ liệu. Module phục vụ luồng làm việc giữa nhân viên (người yêu cầu) và quản lý (người phê duyệt), bám theo PRD bài tập thực tập. Mục tiêu là cung cấp quy trình mua hàng có kiểm soát, rõ trạng thái, và đúng phân quyền.

## Core Value

Người dùng và quản lý có thể xử lý trọn vẹn quy trình yêu cầu mua hàng nội bộ theo đúng nghiệp vụ và phân quyền trong Odoo 16.

## Requirements

### Validated

- ✓ Nền tảng Odoo 16 custom addon đã hoạt động với mô hình ORM, views XML, ACL, wizard và logic compute/onchange — existing
- ✓ Mẫu mở rộng nghiệp vụ theo mô hình parent/line, trạng thái và kiểm soát ghi dữ liệu đã có trong codebase hiện tại — existing
- ✓ Luồng import Excel và xử lý validation theo kiểu business error đã có pattern sẵn để tái sử dụng — existing
- ✓ Phase 1 (Core Data & Access Foundation): Module `purchase_request_custom` với `purchase.request`, `purchase.request.line`, sequence PR00001, defaults (user/date/department/approver), computed totals, delete guard, và security groups + record rules (SECU-01/SECU-02)
- ✓ Phase 3 (Line Pricing, Totals & Write Guardrails): `_onchange_product_id` auto-fill uom_id + vendor price; `create()`/`write()`/`unlink()` ORM overrides enforcing state/role restrictions (LINE-01 through LINE-06, DATA-07, CONS-03, SECU-04)
- ✓ Phase 4 (PRD-Aligned User Interface): Menu hierarchy, tree+form views với statusbar, role-gated workflow buttons, Many2one restrictions, inline editable lines, required fields, và layout bám Picture1 (VIEW-01 through VIEW-07)
- ✓ Phase 5 (Approved-State Excel Export): `action_export_excel()` method với openpyxl → ir.attachment → download URL, button "Xuat Excel" gated by approved state, dual-layer (UI + server) enforcement (EXPO-01 through EXPO-03)

### Active

- [ ] Xây dựng module `purchase_request_custom` với đầy đủ model — Phase 1 complete `purchase.request`, `purchase.request.line`, reject wizard theo PRD
- [ ] Triển khai đầy đủ workflow trạng thái `draft → wait → approved/cancel` cùng quyền thao tác theo vai trò User/Manager
- [x] Hoàn thiện giao diện theo PRD và ảnh mẫu: menu, list/form, statusbar, inline editable line, hạn chế create/edit/open Many2one — Phase 4 complete (VIEW-01..VIEW-07)
- [ ] Áp dụng đầy đủ ràng buộc nghiệp vụ: quyền xóa phiếu, quyền thêm/xóa/sửa line theo trạng thái
- [ ] Hoàn thiện logic nghiệp vụ chi tiết: sequence PR00001, default phòng ban/người yêu cầu, approver theo phòng ban, tổng số lượng/tổng tiền, lấy giá gần nhất từ vendor pricelist
- [x] Bổ sung tính năng xuất Excel khi phiếu ở trạng thái `approved` — Phase 5 complete (EXPO-01..EXPO-03)

### Out of Scope

- Tích hợp mua hàng nâng cao ngoài PRD (RFQ auto generation, approval nhiều cấp, ngân sách đa cấp) — không thuộc phạm vi bài tập thực tập hiện tại
- Mobile app hoặc cổng ngoài Odoo — không cần cho mục tiêu giao bài mentor
- Tối ưu hiệu năng quy mô lớn/kiến trúc phân tán — chưa cần ở phạm vi module nội bộ v1

## Context

- Codebase hiện tại là dự án Odoo dạng brownfield, đã có addon `crm_customer` và `poll`.
- Đã có codebase map trong `.planning/codebase/*` (STACK, ARCHITECTURE, CONVENTIONS, TESTING, CONCERNS...).
- Tech stack thực tế: Odoo 16 + Python + XML + ACL CSV.
- Yêu cầu nguồn nghiệp vụ chính lấy từ `bai2.md` (PRD) và ảnh giao diện `Picture1.png`.
- Người dùng xác nhận v1 cần bao trọn toàn bộ PRD vì là bài tập thực tập do mentor giao.

## Constraints

- **Tech stack**: Bắt buộc dùng Odoo 16 addon pattern (models/views/security/wizard) — để phù hợp hệ thống và mục tiêu thực tập
- **Scope**: V1 bao trọn toàn bộ PRD trong `bai2.md` — theo xác nhận trực tiếp của người dùng
- **Compatibility**: Module phụ thuộc `purchase`, `hr`, `product` — đúng theo PRD
- **Delivery**: Ưu tiên nghiệp vụ đúng yêu cầu hơn mở rộng tính năng ngoài đề bài — tránh scope creep
- **Security**: Phân quyền phải phản ánh đúng vai trò User/Manager và quan hệ quản lý nhân sự — là yêu cầu bắt buộc của đề bài

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| V1 bao trọn toàn bộ PRD `bai2.md` | Người dùng xác nhận đây là bài tập mentor giao, cần đầy đủ yêu cầu | — Pending |
| Triển khai theo addon mới `purchase_request_custom` tách biệt | Giữ ranh giới nghiệp vụ rõ ràng, dễ review/chấm bài | — Pending |
| Bám UI/UX theo ảnh `Picture1.png` và PRD | Đảm bảo đầu ra sát kỳ vọng mentor | — Pending |
| Tận dụng pattern có sẵn trong codebase (state machine, wizard, excel pattern) | Giảm rủi ro kỹ thuật và tăng tốc triển khai | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-03-26 after Phase 05 completion — MILESTONE v1.0 COMPLETE*