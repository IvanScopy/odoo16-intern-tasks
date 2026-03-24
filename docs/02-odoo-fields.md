# Phần 3 & 4: Fields trong Odoo & Fields mặc định

## 1. Các loại Field chính

### 1.1. Char / Text
```python
name = fields.Char(string='Mô tả', help='Mô tả ngắn...')
# Char: giới hạn 255 ký tự, lưu trong varchar
# Text: không giới hạn, lưu trong text
description = fields.Text(string='Mô tả dài')
```
Từ code của bạn: `name` và `import_filename` là Char, `name` (trong CustomerRequest) là Char mô tả nhu cầu.

### 1.2. Integer / Float
```python
qty = fields.Float(
    string='Số lượng',
    digits='Product Unit of Measure',  # format số: phần thập phân tự động
    default=1.0,
)
total_value = fields.Float(
    string='Giá trị',
    digits='Product Price',
)
```
- `digits`: chuỗi tuple `(precision, scale)` hoặc string như `'Product Unit of Measure'` (lấy từ settings)
- `default`: giá trị mặc định khi tạo mới

### 1.3. Boolean
```python
is_active = fields.Boolean(string='Hoạt động', default=True)
```

### 1.4. Date / Datetime
```python
date = fields.Date(
    string='Ngày',
    required=True,
    default=lambda self: fields.Date.today(),
    index=True
)
create_date = fields.Datetime(string='Ngày tạo')  # tự động
write_date = fields.Datetime(string='Ngày sửa')  # tự động
```
Cách đọc/ghi date:
```python
from datetime import datetime
# Đọc
record_date = fields.Date.today()
# Ghi (phải là date object, không phải string)
vals['date'] = fields.Date.today()
# Parse string thành date
from datetime import datetime
deadline = datetime.strptime(json_data['date_deadline'], '%Y-%m-%d').date()
```

### 1.5. Binary
```python
import_file = fields.Binary(
    string='File Excel',
    required=True,
)
# Lưu trữ dạng base64. Trong DB: bytea
# Cần fields.Char để lưu filename
import_filename = fields.Char(string='Filename')
```

### 1.6. HTML
```python
description = fields.Html(string='Nội dung HTML', sanitize=True)
```
`sanitize=True`: loại bỏ script nguy hiểm.

---

## 2. Relational Fields (Trường quan hệ) - QUAN TRỌNG NHẤT

### 2.1. Many2one - Nhiều record → 1 record (Many-to-One)

```python
# Cấu trúc:
# Nhiều CustomerRequest → 1 Product
product_id = fields.Many2one(
    comodel_name='product.product',   # Model đích
    string='Sản phẩm',                 # Label hiển thị
    required=True,                     # Bắt buộc nhập
    ondelete='restrict',                # Xử lý khi xóa record cha
    index=True,                        # Tạo index DB để tìm nhanh
)
```

**`ondelete`** có 4 giá trị:
| Giá trị | Hành vi khi xóa cha |
|---|---|
| `cascade` | Xóa tất cả record con |
| `restrict` | Không cho xóa cha (báo lỗi) |
| `set null` | Set field về NULL |
| `set default` | Set về giá trị mặc định |

**`domain`**: lọc các record có thể chọn
```python
opportunity_id = fields.Many2one(
    comodel_name='crm.lead',
    domain=[('type', '=', 'opportunity')]
    # Chỉ hiện các lead có type='opportunity'
)
```

**Sử dụng trong code:**
```python
# Đọc
product_name = request.product_id.name
# Ghi bằng id
request.write({'product_id': product_id})
# Ghi bằng browse
request.write({'product_id': product_record})
```

### 2.2. One2many - 1 record → Nhiều record (One-to-Many)

```python
# Cấu trúc: 1 Opportunity có NHIỀU CustomerRequest
request_ids = fields.One2many(
    comodel_name='crm.customer.request',  # Model con
    inverse_name='opportunity_id',         # Trỏ ngược lại field Many2one ở model con
    string='Nhu cầu của KH'
)
```

**Quan trọng**: One2many là mặt "1" của quan hệ. Nó cần `inverse_name` trỏ đến field Many2one ở model con.

**Sử dụng trong code:**
```python
# Đọc list các record con
for req in opportunity.request_ids:
    print(req.qty)

# Ghi (thêm/bớt) bằng Command
from odoo.fields import Command
vals = {
    'request_ids': [
        Command.create({
            'product_id': product_id,
            'qty': 5.0,
        }),
    ]
}
# Các loại Command:
# Command.create(vals)  → tạo mới
# Command.update(id, vals)  → cập nhật
# Command.delete(id)  → xóa
# Command.link(id)  → liên kết đã tồn tại
# Command.clear()  → xóa tất cả
# Command.set([id1, id2])  → thay thế toàn bộ
```

### 2.3. Many2many - Nhiều ↔ Nhiều (Many-to-Many)

```python
tag_ids = fields.Many2many(
    comodel_name='crm.tag',
    relation='crm_lead_tag_rel',      # Tên bảng trung gian (tự tạo)
    column1='lead_id',
    column2='tag_id',
    string='Tags'
)
```
Odoo tự tạo bảng trung gian `crm_lead_tag_rel` với 2 cột `lead_id` và `tag_id`.

---

## 3. Computed Fields (Trường tính toán)

```python
unit_price = fields.Float(
    string='Đơn giá',
    compute='_compute_unit_price',    # Method tính toán
    store=True,                       # Lưu vào DB sau khi tính
    # store=True: chỉ tính lại khi các phụ thuộc thay đổi
    # store=False (mặc định): tính lại mỗi lần đọc
)

@api.depends('product_id')           # @api.depends: list các field phụ thuộc
def _compute_unit_price(self):
    for record in self:
        if record.product_id:
            record.unit_price = record.product_id.lst_price
        else:
            record.unit_price = 0.0
```

**@api.depends** - BẮT BUỘC phải có khi compute. Odoo dùng nó để biết khi nào cần tính lại.

**compute_sudo**: mặc định computed field tính với quyền user hiện tại. Nếu cần tính với quyền admin, thêm `compute_sudo=True`.

---

## 4. Default Fields có sẵn trong mọi Model

Mọi model đều tự động có các trường:

| Field | Type | Ý nghĩa |
|---|---|---|
| `id` | Integer | Khóa chính |
| `create_date` | Datetime | Ngày tạo |
| `create_uid` | Many2one | User tạo |
| `write_date` | Datetime | Ngày sửa cuối |
| `write_uid` | Many2one | User sửa cuối |
| `display_name` | Char | Tên hiển thị (computed) |
| `__last_update` | Datetime | Cache tracker |

Với TransientModel: thêm `create_date` nhưng KHÔNG có `create_uid`... (vì dữ liệu tạm).

---

## 5. Selection - Dropdown

```python
priority = fields.Selection([
    ('0', 'Thấp'),
    ('1', 'Bình thường'),
    ('2', 'Cao'),
], string='Ưu tiên', default='1')

type = fields.Selection([
    ('lead', 'Lead'),
    ('opportunity', 'Cơ hội'),
], string='Loại', default='lead')
```

---

## 6. Các thuộc tính thường dùng cho Field

| Thuộc tính | Ý nghĩa |
|---|---|
| `string` | Nhãn hiển thị |
| `help` | Chú thích (tooltip) |
| `readonly` | Chỉ đọc |
| `required` | Bắt buộc nhập |
| `index` | Tạo index database |
| `default` | Giá trị mặc định |
| `copy` | Có copy khi duplicate record (mặc định True, False cho computed) |
| `groups` | Giới hạn quyền truy cập field |

```python
# Ví dụ: field readonly nhưng vẫn force_save (lưu khi import)
unit_price = fields.Float(readonly=1, force_save=True)
```

---

## 7. Đặt tên field - Quy tắc

- Tên field: snake_case (ví dụ: `total_request_qty`, `request_total_value`)
- Tên unique trong model
- Nên có prefix tránh trùng: `request_xxx` cho trường thuộc module
- Nên tránh trùng với field có sẵn của model gốc (crm.lead đã có `name`, `partner_name`...)
