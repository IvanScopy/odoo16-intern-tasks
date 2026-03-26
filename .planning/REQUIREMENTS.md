# Requirements: Module Quản lý Yêu cầu Mua hàng

**Defined:** 2026-03-24
**Core Value:** Người dùng và quản lý có thể xử lý trọn vẹn quy trình yêu cầu mua hàng nội bộ theo đúng nghiệp vụ và phân quyền trong Odoo 16.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Security & Roles

- [ ] **SECU-01**: User role chỉ xem được các phiếu `purchase.request` do chính họ tạo.
- [ ] **SECU-02**: Manager role xem được phiếu của bản thân và phiếu của nhân viên cấp dưới thuộc phạm vi quản lý.
- [ ] **SECU-03**: Chỉ Manager được thực hiện hành động phê duyệt và từ chối khi phiếu ở trạng thái `wait`.
- [ ] **SECU-04**: Người dùng không có quyền phù hợp không thể cập nhật trường ngoài whitelist theo state/role qua backend API/ORM.

### Data Models

- [x] **DATA-01**: Hệ thống có model `purchase.request` với đầy đủ trường theo PRD.
- [x] **DATA-02**: Hệ thống có model `purchase.request.line` với đầy đủ trường theo PRD.
- [ ] **DATA-03**: Hệ thống có model wizard `purchase.request.reject.wizard` để nhập lý do từ chối.
- [x] **DATA-04**: Trường `name` của `purchase.request` tự sinh theo sequence định dạng `PR00001`.
- [x] **DATA-05**: Trường mặc định trên `purchase.request` gồm `request_id=env.user`, `date=today`, `department_id` theo người tạo khi xác định được.
- [x] **DATA-06**: Trường `approver_id` được suy ra tự động theo quản lý của phòng ban đã chọn.
- [ ] **DATA-07**: Trường `total_qty` và `total_amount` được compute chính xác theo các dòng chi tiết.

### Workflow & Actions

- [x] **FLOW-01**: Phiếu mới tạo có trạng thái mặc định `draft`.
- [ ] **FLOW-02**: Ở `draft`, người dùng có thể bấm “Gửi yêu cầu” để chuyển sang `wait`.
- [ ] **FLOW-03**: Ở `wait`, người dùng có thể bấm “Quay lại” để chuyển về `draft`.
- [ ] **FLOW-04**: Ở `wait`, Manager có thể bấm “Phê duyệt” để chuyển sang `approved` và cập nhật `date_approve`.
- [ ] **FLOW-05**: Ở `wait`, Manager có thể bấm “Từ chối” để mở wizard nhập lý do rồi chuyển sang `cancel`.
- [ ] **FLOW-06**: Mọi chuyển trạng thái ngoài luồng chuẩn đều bị chặn ở server-side.

### Line Logic & Pricing

- [x] **LINE-01**: Khi chọn `product_id`, hệ thống tự điền `uom_id` tương ứng.
- [x] **LINE-02**: Khi chọn `product_id`, hệ thống tự lấy `price_unit` theo giá mua gần nhất từ vendor pricelist với tiêu chí xác định rõ ràng.
- [ ] **LINE-03**: Trường `total` trên dòng chi tiết được compute đúng theo công thức đã chốt trong implementation.
- [x] **LINE-04**: Ở `draft`, người dùng có thể thêm/xóa dòng chi tiết của phiếu.
- [x] **LINE-05**: Ở trạng thái khác `draft`, người dùng không thể thêm/xóa dòng chi tiết.
- [x] **LINE-06**: Ở `wait`, Manager chỉ được sửa trường `qty_approve` trên dòng chi tiết.

### Views & UX

- [x] **VIEW-01**: Có menu gốc “Quản lý yêu cầu mua hàng” và 2 submenu đúng PRD.
- [x] **VIEW-02**: Submenu “Chi tiết yêu cầu” hiển thị list `purchase.request.line` ở chế độ không cho create/edit/delete trực tiếp.
- [ ] **VIEW-03**: Form `purchase.request` hiển thị `state` bằng statusbar ở header.
- [ ] **VIEW-04**: Các trường Many2one chính trên form được cấu hình `no_create`, `no_create_edit`, `no_open`.
- [ ] **VIEW-05**: Tree `request_line_ids` editable inline (`editable="bottom"`) đúng phạm vi cho phép theo trạng thái.
- [ ] **VIEW-06**: Các trường bắt buộc trong nghiệp vụ được đặt required đúng trên model/view.
- [ ] **VIEW-07**: Bố cục và hành vi UI bám sát PRD và ảnh mẫu `Picture1.png`.

### Business Constraints

- [x] **CONS-01**: Chỉ cho phép xóa `purchase.request` khi ở trạng thái `draft`.
- [x] **CONS-02**: Nếu xóa ngoài `draft`, hệ thống raise `UserError` với thông điệp nghiệp vụ yêu cầu.
- [x] **CONS-03**: Quyền thêm/xóa/sửa line theo trạng thái được enforce ở server-side, không chỉ ở XML attrs.

### Export

- [x] **EXPO-01**: Ở trạng thái `approved`, phiếu có action xuất Excel danh sách dòng chi tiết.
- [x] **EXPO-02**: File Excel chứa các cột tối thiểu: Tên Sản phẩm, Số lượng, Đơn vị tính.
- [x] **EXPO-03**: Ở trạng thái khác `approved`, action xuất Excel không khả dụng hoặc bị chặn rõ ràng.

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Purchasing Automation

- **AUTO-01**: Tự động sinh RFQ/PO từ phiếu đã duyệt.
- **AUTO-02**: Thiết lập rule gom nhiều phiếu thành một đợt mua.

### Approval Extension

- **APRV-01**: Hỗ trợ phê duyệt nhiều cấp theo hạn mức.
- **APRV-02**: SLA/nhắc việc tự động cho người phê duyệt.

### Budget & Analytics

- **BUDG-01**: Kiểm soát ngân sách theo phòng ban trước khi phê duyệt.
- **BUDG-02**: Dashboard phân tích nhu cầu mua theo kỳ.

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Auto RFQ/PO trong v1 | Không có trong PRD mentor giao; tăng độ phức tạp tích hợp purchase |
| Multi-level approval | PRD chỉ yêu cầu 2 vai trò User/Manager |
| Mobile app/portal ngoài Odoo backend | Không thuộc mục tiêu bài tập thực tập nội bộ |
| Tối ưu hiệu năng quy mô lớn | Không phải ràng buộc bắt buộc cho bài tập hiện tại |
| Tích hợp ngân sách kế toán chuyên sâu | PRD không yêu cầu |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| SECU-01 | Phase 1 | Pending |
| SECU-02 | Phase 1 | Pending |
| SECU-03 | Phase 2 | Pending |
| SECU-04 | Phase 3 | Complete |
| DATA-01 | Phase 1 | Complete |
| DATA-02 | Phase 1 | Complete |
| DATA-03 | Phase 2 | Pending |
| DATA-04 | Phase 1 | Complete |
| DATA-05 | Phase 1 | Complete |
| DATA-06 | Phase 1 | Complete |
| DATA-07 | Phase 3 | Pending |
| FLOW-01 | Phase 1 | Complete |
| FLOW-02 | Phase 2 | Pending |
| FLOW-03 | Phase 2 | Pending |
| FLOW-04 | Phase 2 | Pending |
| FLOW-05 | Phase 2 | Pending |
| FLOW-06 | Phase 2 | Pending |
| LINE-01 | Phase 3 | Complete |
| LINE-02 | Phase 3 | Complete |
| LINE-03 | Phase 3 | Pending |
| LINE-04 | Phase 3 | Pending |
| LINE-05 | Phase 3 | Pending |
| LINE-06 | Phase 3 | Pending |
| VIEW-01 | Phase 4 | Complete |
| VIEW-02 | Phase 4 | Complete |
| VIEW-03 | Phase 4 | Pending |
| VIEW-04 | Phase 4 | Pending |
| VIEW-05 | Phase 4 | Pending |
| VIEW-06 | Phase 4 | Pending |
| VIEW-07 | Phase 4 | Pending |
| CONS-01 | Phase 1 | Complete |
| CONS-02 | Phase 1 | Complete |
| CONS-03 | Phase 3 | Pending |
| EXPO-01 | Phase 5 | Complete |
| EXPO-02 | Phase 5 | Complete |
| EXPO-03 | Phase 5 | Complete |

**Coverage:**
- v1 requirements: 36 total
- Mapped to phases: 36
- Unmapped: 0
- Duplicated across phases: 0

---
*Requirements defined: 2026-03-24*
*Last updated: 2026-03-24 after roadmap creation*
