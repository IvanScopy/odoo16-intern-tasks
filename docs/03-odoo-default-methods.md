# Phần 5: Các Method mặc định của Model

## 1. CRUD Operations (Tự động có)

### 1.1. create() - Tạo record mới
```python
# models/crm_lead_inherit.py
lead = request.env['crm.lead'].sudo().create(lead_vals)

# Trong model:
vals = {
    'name': 'Lead mới',
    'partner_name': 'Công ty ABC',
    'email_from': 'contact@abc.com',
}
record = self.env['crm.customer.request'].create(vals)
# Trả về record mới tạo
```
- Override create() để xử lý trước/sau khi tạo:
```python
def create(self, vals):
    vals['name'] = vals.get('name', 'Auto').upper()
    record = super().create(vals)
    # Xử lý sau khi tạo
    return record
```

### 1.2. write() - Cập nhật record
```python
# Override write để validate trước khi ghi
# models/crm_lead_inherit.py
def write(self, vals):
    if 'request_ids' in vals:
        for record in self:
            if record.type == 'opportunity' and record.probability != 0:
                raise ValidationError('Không thể sửa nhu cầu')
    return super().write(vals)
# super().write(vals) → gọi logic gốc để thực hiện ghi
# ValidationError từ odoo.exceptions: dùng để hiển thị lỗi cho user
```
- `write()` trả về `True/False`
- Một `write()` ghi nhiều record cùng lúc (batch operation)

### 1.3. unlink() - Xóa record
```python
record.unlink()
# Override để kiểm tra trước khi xóa
def unlink(self):
    for record in self:
        if record.state == 'done':
            raise UserError('Không thể xóa bản ghi đã hoàn thành')
    return super().unlink()
```

### 1.4. read() - Đọc field
```python
# Mặc định đã có qua ORM
record.read(['name', 'qty'])
# Trả về list dict
```

### 1.5. copy() - Nhân bản
```python
record.copy()  # Mặc định copy tất cả field (trừ field có copy=False)
# Override để đổi tên khi copy:
def copy(self, default=None):
    default = dict(default or {}, name=f"{self.name} (Copy)")
    return super().copy(default)
```

---

## 2. Search & Browse

```python
# browse - lấy record từ id
record = self.env['crm.customer.request'].browse(some_id)

# search - tìm kiếm
requests = self.env['crm.customer.request'].search([
    ('product_id', '=', product_id),
    ('qty', '>=', 1),
    '|',  # OR
    ('date', '>=', date1),
    ('date', '<=', date2),
])
# Toán tử domain:
# =, !=, >, <, >=, <=
# like, ilike (case-sensitive/insensitive)
# =like, =ilike (SQL LIKE pattern)
# in, not in (trong danh sách)
# !, |, & (NOT, OR, AND)
# child_of (record hoặc con cháu)

# search_count
count = self.env['crm.customer.request'].search_count([...])

# search_read - search + read gộp
records = self.env['crm.customer.request'].search_read(
    domain=[('qty', '>', 0)],
    fields=['name', 'qty', 'date'],
    limit=10,
)
```

---

## 3. Action Methods (Gọi từ UI)

Action methods là các method mà **button trên form gọi**.

### Ví dụ từ code của bạn:

```python
# models/crm_lead_inherit.py - Button "Tạo báo giá"
def action_new_quotation(self):
    self.ensure_one()  # Đảm bảo chỉ có 1 record, không thì raise error
    action = self.env["ir.actions.actions"]._for_xml_id(
        "sale_crm.sale_action_quotations_new"
    )
    # Lấy action từ module sale_crm bằng external ID

    quotation_context = self._prepare_opportunity_quotation_context()
    # Context chuẩn bị dữ liệu mặc định cho quotation

    order_lines = []
    for req in self.request_ids:
        if req.product_id:
            order_lines.append(Command.create({
                'product_id': req.product_id.id,
                'product_uom_qty': req.qty,
            }))
    # Chuẩn bị dòng sản phẩm cho báo giá

    quotation_context['default_order_line'] = order_lines
    quotation_context['search_default_opportunity_id'] = self.id
    action['context'] = quotation_context
    return action
    # Trả về dict action để Odoo mở form tương ứng
```

```python
# Button "Import Excel" - Mở wizard
def action_import_requests(self):
    self.ensure_one()
    return {
        'name': 'Import nhu cau tu Excel',
        'type': 'ir.actions.act_window',
        'res_model': 'crm.customer.request.import.wizard',
        'view_mode': 'form',
        'target': 'new',         # 'new' = popup modal
        'context': {'default_opportunity_id': self.id}
    }
```

---

## 4. Workflow / Stage Methods

```python
# Các method mặc định của crm.lead:
# action_set_lost()    - Đánh dấu thua
# action_set_won()     - Đánh dấu thắng
# action_set_new()     - Chuyển về lead mới
# action_schedule_meeting()  - Lên lịch họp
# action_send_mail()   - Gửi email

# Gọi từ button:
# <button name="action_set_won" type="object" string="Mark Won"/>
# type="object" → gọi method trong model
# type="action" → gọi ir.actions
```

---

## 5. Các method lifecycle

```python
# Gọi khi form được mở (mặc định không có)
def _compute_display_name(self):
    return super()._compute_display_name()

# @api.onchange - Tự động tính/reload khi field thay đổi
@api.onchange('product_id')
def _onchange_product(self):
    if self.product_id:
        self.unit_price = self.product_id.lst_price
    # Trả về warning/dialog nếu cần:
    return {
        'warning': {
            'title': 'Cảnh báo',
            'message': 'Giá đã được cập nhật'
        }
    }
```

---

## 6. Các method ORM quan trọng khác

| Method | Chức năng |
|---|---|
| `mapped(field)` | Lấy giá trị field từ tất cả record trong recordset |
| `filtered(func)` | Lọc recordset theo điều kiện |
| `sorted(key)` | Sắp xếp recordset |
| `exists()` | Trả về recordset chỉ chứa các record còn tồn tại trong DB |
| `ensure_one()` | Đảm bảo recordset chỉ có 1 record |
| `with_context(ctx)` | Tạo recordset mới với context khác |
| `sudo()` | Tạo recordset chạy với quyền admin |
| `with_company(company)` | Chạy với quyền công ty cụ thể |
| `default_get(fields)` | Lấy giá trị mặc định của các field |
| `load(allfields, data)` | Load dữ liệu từ import |

---

## 7. Button Types trong View

```xml
<!-- Gọi method trong model -->
<button name="action_new_quotation" type="object" string="Tạo báo giá"/>

<!-- Gọi action (ir.actions) -->
<button name="%(action_id)d" type="action" string="Import"/>

<!-- Special buttons -->
<button string="Hủy" special="cancel"/>  <!-- Đóng modal -->
<button string="Lưu" special="save"/>     <!-- Lưu và đóng -->
<button string="Lưu mới" special="save_and_new"/>  <!-- Lưu và mở form mới -->
<button string="Lưu và tạo mới" special="save_and_new"/>
<button string="Tạo" name="action_create" type="object" class="oe_highlight"/>
<!-- class="oe_highlight" → nút màu xanh dương -->
```
