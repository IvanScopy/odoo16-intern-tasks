# Roadmap: Module Quản lý Yêu cầu Mua hàng

## Overview

Lộ trình v1 tập trung đưa module `purchase_request_custom` từ nền tảng dữ liệu/phân quyền đến quy trình duyệt đầy đủ, sau đó khóa chặt logic dòng chi tiết ở server-side, hoàn thiện UI theo PRD/ảnh mẫu, và kết thúc bằng xuất Excel chỉ cho phiếu đã duyệt. Thứ tự này đi theo dependency thực tế của nghiệp vụ để mỗi phase đều tạo ra một năng lực người dùng có thể kiểm chứng.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Core Data & Access Foundation** - Thiết lập model cốt lõi, sequence, default và phạm vi truy cập theo vai trò.
- [x] **Phase 2: Approval Workflow & Rejection Control** - Hoàn thiện luồng gửi/duyệt/từ chối với kiểm soát chuyển trạng thái chặt chẽ.
- [ ] **Phase 3: Line Pricing, Totals & Write Guardrails** - Khóa logic dòng chi tiết, giá mua gần nhất, compute tổng và whitelist ghi dữ liệu.
- [ ] **Phase 4: PRD-Aligned User Interface** - Hoàn thiện menu/view/statusbar/inline edit theo đúng PRD và ảnh mẫu.
- [x] **Phase 5: Approved-State Excel Export** - Cung cấp xuất Excel cho phiếu approved và chặn rõ ràng ngoài trạng thái cho phép. (completed 2026-03-26)

## Phase Details

### Phase 1: Core Data & Access Foundation
**Goal**: Người dùng có thể tạo phiếu yêu cầu mua với dữ liệu nền đúng chuẩn và chỉ nhìn thấy đúng phạm vi phiếu theo vai trò.
**Depends on**: Nothing (first phase)
**Requirements**: SECU-01, SECU-02, DATA-01, DATA-02, DATA-04, DATA-05, DATA-06, FLOW-01, CONS-01, CONS-02
**Success Criteria** (what must be TRUE):
  1. User có thể tạo phiếu mới và hệ thống tự gán mã `PRxxxxx`, trạng thái mặc định `draft`, người yêu cầu/ngày/phòng ban mặc định đúng quy tắc.
  2. Trên phiếu, `approver_id` được suy ra tự động theo phòng ban đã chọn khi có dữ liệu quản lý hợp lệ.
  3. User role chỉ xem được phiếu do chính họ tạo, còn Manager role xem được phiếu của bản thân và nhân viên cấp dưới.
  4. User có thể xóa phiếu khi đang `draft`, nhưng nếu xóa ngoài `draft` thì nhận `UserError` nghiệp vụ rõ ràng.
**Plans**: 2 plans
Plans:
- [x] 01-01-PLAN.md -- Module skeleton, core models (purchase.request + purchase.request.line), sequence, defaults, onchange, compute, delete guard
  [x] 01-02-PLAN.md -- Security groups, ACL CSV, record rules for User/Manager visibility

### Phase 2: Approval Workflow & Rejection Control
**Goal**: Người dùng và quản lý có thể vận hành đầy đủ luồng `draft -> wait -> approved/cancel` đúng quyền hành động.
**Depends on**: Phase 1
**Requirements**: DATA-03, FLOW-02, FLOW-03, FLOW-04, FLOW-05, FLOW-06, SECU-03
**Success Criteria** (what must be TRUE):
  1. Ở `draft`, user có thể bấm "Gửi yêu cầu" để chuyển sang `wait`.
  2. Ở `wait`, user có thể bấm "Quay lại" để trả phiếu về `draft`.
  3. Ở `wait`, chỉ Manager mới có thể "Phê duyệt" và khi duyệt thành công thì `date_approve` được ghi nhận.
  4. Ở `wait`, Manager có thể "Từ chối", wizard bắt buộc nhập lý do và phiếu chuyển sang `cancel`.
  5. Mọi cập nhật chuyển trạng thái ngoài luồng chuẩn đều bị chặn ở server-side.
**Plans**: 2 plans
Plans:
  [x] 02-01-PLAN.md -- Workflow action methods (submit/return/approve/reject) + rejection storage fields on purchase.request
  [x] 02-02-PLAN.md -- Reject wizard model (purchase.request.reject.wizard) + modal form view XML

### Phase 3: Line Pricing, Totals & Write Guardrails
**Goal**: Dòng chi tiết hoạt động đúng giá trị nghiệp vụ và mọi quyền sửa dữ liệu theo state/role được enforce ở backend.
**Depends on**: Phase 2
**Requirements**: LINE-01, LINE-02, LINE-03, LINE-04, LINE-05, LINE-06, DATA-07, CONS-03, SECU-04
**Success Criteria** (what must be TRUE):
  1. Khi chọn sản phẩm trên dòng chi tiết, hệ thống tự điền đúng `uom_id` và `price_unit` theo quy tắc "giá mua gần nhất" đã chốt.
  2. `total` của từng dòng và `total_qty`/`total_amount` của phiếu luôn tính đúng khi dữ liệu dòng thay đổi.
  3. Ở `draft`, user có thể thêm/xóa dòng chi tiết; ngoài `draft` thì không thể thêm/xóa dòng.
  4. Ở `wait`, Manager chỉ sửa được `qty_approve`; các trường khác bị chặn ghi ở server-side.
  5. Người dùng không đủ quyền không thể cập nhật các trường ngoài whitelist qua ORM/API dù bỏ qua UI.
**Plans**: 2 plans
Plans:
- [x] 03-01-PLAN.md -- Onchange product auto-fill uom_id and price_unit (LINE-01, LINE-02)
- [x] 03-02-PLAN.md -- Server-side create/write/unlink guardrails (LINE-04/05/06, CONS-03, SECU-04)

### Phase 4: PRD-Aligned User Interface
**Goal**: Người dùng thao tác module qua giao diện bám sát PRD và ảnh mẫu, phản ánh đúng quyền và trạng thái.
**Depends on**: Phase 3
**Requirements**: VIEW-01, VIEW-02, VIEW-03, VIEW-04, VIEW-05, VIEW-06, VIEW-07
**Success Criteria** (what must be TRUE):
  1. Người dùng thấy menu gốc "Quản lý yêu cầu mua hàng" với đúng 2 submenu theo PRD.
  2. Submenu "Chi tiết yêu cầu" hiển thị list dòng ở chế độ read-only (không create/edit/delete trực tiếp).
  3. Form `purchase.request` hiển thị `state` bằng statusbar và tree `request_line_ids` editable inline đúng phạm vi trạng thái cho phép.
  4. Các Many2one chính trên form không cho create/create-edit/open từ UI nhanh.
  5. Bố cục màn hình và required fields bám sát PRD + `Picture1.png`.
**Plans**: 2 plans
Plans:
- [x] 04-01-PLAN.md -- Menu hierarchy + read-only detail list view (VIEW-01, VIEW-02)
- [x] 04-02-PLAN.md -- purchase.request tree/form with statusbar, workflow buttons, Many2one restrictions, inline lines, required fields, and Picture1 layout parity (VIEW-03, VIEW-04, VIEW-05, VIEW-06, VIEW-07)
**UI hint**: yes

### Phase 5: Approved-State Excel Export
**Goal**: Người dùng có thể xuất dữ liệu dòng chi tiết sang Excel khi phiếu đã duyệt và nhận phản hồi rõ ràng ở trạng thái không hợp lệ.
**Depends on**: Phase 4
**Requirements**: EXPO-01, EXPO-02, EXPO-03
**Success Criteria** (what must be TRUE):
  1. Khi phiếu ở `approved`, người dùng có thể thực hiện action xuất Excel và tải file thành công.
  2. File Excel chứa tối thiểu các cột: Tên Sản phẩm, Số lượng, Đơn vị tính.
  3. Khi phiếu không ở `approved`, action export bị ẩn hoặc bị chặn với thông báo rõ ràng.
**Plans**: 1 plan
Plans:
- [x] 05-01-PLAN.md -- action_export_excel() method + "Xuat Excel" button in form header, gated by approved state (EXPO-01, EXPO-02, EXPO-03)

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Core Data & Access Foundation | 1/2 | In Progress | |
| 2. Approval Workflow & Rejection Control | 2/2 | Completed | Yes |
| 3. Line Pricing, Totals & Write Guardrails | 0/2 | Not started | - |
| 4. PRD-Aligned User Interface | 0/2 | Not started | - |
| 5. Approved-State Excel Export | 1/1 | Complete   | 2026-03-26 |
