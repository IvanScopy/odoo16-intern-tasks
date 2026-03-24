# Phần 2: Models trong Odoo

## 1. Khái niệm

Model trong Odoo là class Python kế thừa từ `models.Model`. Mỗi model tương ứng với một bảng trong database.

## 2. Cú pháp khai báo

```python
from odoo import models, fields, api

class ModelName(models.Model):
    _name = 'module.model_name'
    _description = 'Mô tả model'
    _order = 'create_date desc, id desc'
    _inherit = 'base.model'  # (tuỳ chọn) kế thừa từ model khác
```

## 3. Các loại Model

### 3.1. Model thường (models.Model)
- Lưu trữ dữ liệu vĩnh viễn trong database
- Ví dụ từ code của bạn:

```python
# models/crm_customer_request.py
class CustomerRequest(models.Model):
    _name = 'crm.customer.request'
    _description = 'Nhu cầu khách hàng'
    _order = 'date desc, id desc'
```

### 3.2. Transient Model (models.TransientModel)
- Dữ liệu tạm, bị xóa định kỳ (cleanup)
- Dùng cho Wizard (cửa sổ popup nhập liệu)
- Ví dụ từ code của bạn:

```python
# models/import_wizard.py
class CustomerRequestImportWizard(models.TransientModel):
    _name = 'crm.customer.request.import.wizard'
    _description = 'Import nhu cầu KH từ file Excel'
    # Wizard này dùng để import Excel, sau khi xong dữ liệu được ghi vào
    # crm.customer.request (model thường), rồi wizard tự xóa
```

### 3.3. Abstract Model (models.AbstractModel)
- Không tạo bảng, chỉ dùng để share code (mixin)
- Ví dụ: `mail.thread` (abstract model cho notification)

## 4. _inherit - Kế thừa Model

### Kế thừa để mở rộng (thêm trường, method)
```python
# models/crm_lead_inherit.py - Mở rộng model có sẵn crm.lead
class CrmLeadExtend(models.Model):
    _name = 'crm.lead'          # TRÙNG tên với model gốc
    _inherit = 'crm.lead'       # Kế thừa từ crm.lead gốc
```
Khi `_name` trùng `_inherit`, Odoo hiểu là **mở rộng** model đó, không tạo model mới. Bạn chỉ thêm trường `request_ids`, `total_request_qty`, `request_total_value` và method mới.

### Kế thừa để tạo model mới (prototype)
```python
class NewModel(models.Model):
    _name = 'module.new_model'
    _inherit = 'base.model'  # Lấy toàn bộ cấu trúc từ base.model
```

## 5. Các thuộc tính quan trọng của Model

| Thuộc tính | Ý nghĩa |
|---|---|
| `_name` | Tên model (định danh duy nhất, format: `module.model`) |
| `_description` | Mô tả hiển thị trong UI |
| `_order` | Sắp xếp mặc định trong list view |
| `_inherit` | Model cha cần kế thừa |
| `_table` | Tên bảng DB (mặc định tự tạo từ `_name`) |
| `_rec_name` | Trường dùng làm tên hiển thị (mặc định `name`) |
| `_sql_constraints` | Ràng buộc database |

## 6. Ánh xạ ra Database

- `_name = 'crm.customer.request'` → bảng `crm_customer_request` (dấu chấm thành gạch dưới)
- ORM tự động tạo bảng khi upgrade module
- Xem SQL: Settings → Technical → Database Structure → Models

## 7. Cách sử dụng Model trong code

```python
# Đọc record
record = self.env['crm.customer.request'].browse(record_id)

# Tìm kiếm
requests = self.env['crm.customer.request'].search([
    ('opportunity_id', '=', opportunity_id),
    ('date', '>=', start_date)
])

# Tạo mới
new_record = self.env['crm.customer.request'].create(vals)

# Ghi (cập nhật)
record.write({'qty': 5.0})

# Xóa
record.unlink()

# Đếm
count = self.env['crm.customer.request'].search_count([...])
```

## 8. Context trong Model

```python
# models/import_wizard.py - Ví dụ đọc context để lấy active_id
active_id = self.env.context.get('active_id')
active_model = self.env.context.get('active_model')
opportunity = self.env['crm.lead'].browse(active_id)
```

Context truyền từ Action/View xuống Model, chứa `active_id`, `active_model`, và các biến tùy chỉnh khác.

## 9. Self trong Model

```python
# self là tập hợp các record đang được xử lý
for record in self:
    record.unit_price = record.product_id.lst_price

# Một số method chỉ xử lý 1 record:
def action_new_quotation(self):
    self.ensure_one()  # Đảm bảo chỉ 1 record, không thì raise error
```

## 10. Quy tắc quan trọng

1. **Tên model phải unique** toàn cục (toàn hệ thống Odoo)
2. **Sao chép module khác**: đặt prefix theo tên module (`crm_customer.request`)
3. **Kế thừa**: dùng `_inherit`, không dùng `_inherits`
4. **Thứ tự khi override**: gọi `super().method()` để giữ logic gốc
5. **Recordset**: `self` luôn là recordset (danh sách record), không phải 1 record đơn lẻ (trừ khi dùng `ensure_one()`)
