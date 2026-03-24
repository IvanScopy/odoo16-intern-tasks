## Ngày 1: Cài đặt môi trường, làm quen với Odoo

- Tìm hiểu tổng quan về Odoo và kiến trúc hệ thống
- Cài đặt các công cụ cần thiết:
    - Python
    - PostgreSQL
    - Odoo source code
- Thiết lập môi trường phát triển (virtual environment)
- Chạy thử Odoo server thành công
- Truy cập giao diện web

**Kết quả đạt được:**

- Môi trường Odoo hoạt động

---

## Ngày 2: ORM, Model, View và XML trong Odoo

### 1. Cấu trúc module Poll

Module `poll` trong Odoo có cấu trúc chuẩn:

thông qua lệnh "python ../odoo-16/odoo-bin scaffold poll ."

```
poll/
├── __init__.py            # Import các module con
├── __manifest__.py        # Khai báo metadata của module
├── models/
│   ├── __init__.py
│   └── models.py          # Định nghĩa các model (business objects)
├── views/
│   ├── views.xml         # Menu, Action, Form View, Tree View
│   └── templates.xml      # Web templates (QWeb)
├── controllers/
│   ├── __init__.py
│   └── controllers.py     # HTTP routes cho website
├── security/
│   └── ir.model.access.csv # Phân quyền truy cập
└── demo/
    └── demo.xml           # Dữ liệu mẫu (khi cài với demo=True)
```

---

### 2. ORM trong Odoo (`models.py`)

ORM (Object Relational Mapping) là layer trung gian giữa Python code và PostgreSQL.

#### 2.1. Model cơ bản

```python
from odoo import models, fields, api

class PollQuestion(models.Model):
    _name = 'poll.question'
    _description = 'Câu hỏi khảo sát'

    name = fields.Char(string='Nội dung câu hỏi', required=True)
    is_active = fields.Boolean(string='Kích hoạt', default=True)
```

**Phân biệt `_name` và `name` (field):**

| Khái niệm | Giá trị | Ý nghĩa |
|-----------|---------|---------|
| `_name` (class attr) | `'poll.question'` | Tên model, quyết định tên bảng DB là `poll_question` |
| `name` (field) | `'Câu hỏi A'` | Dữ liệu thực tế, lưu trong cột `name` của bảng `poll_question` |

Odoo tự động chuyển `.` trong `_name` thành `_` cho tên bảng:
- `poll.question` → bảng: `poll_question`
- `play.noob` → bảng: `play_noob`

Convention: `module.model` — phần trước `.` là tên module, phần sau là tên model.

#### 2.2. Các thuộc tính class phổ biến của Model

| Thuộc tính | Ví dụ | Ý nghĩa |
|-----------|--------|---------|
| `_name` | `'poll.question'` | Bắt buộc — tên model |
| `_description` | `'Câu hỏi khảo sát'` | Mô tả hiển thị |
| `_inherit` | `'mail.thread'` | Kế thừa từ model khác |
| `_order` | `'sequence, name ASC'` | Sắp xếp mặc định |
| `_rec_name` | `'name'` | Trường dùng làm tên hiển thị |
| `_sql_constraints` | `['uniq_name', 'unique(name)', 'Trùng!']` | Ràng buộc DB |
| `_transient` | `True` | Model tạm (wizard), tự xóa sau 7 ngày |
| `_parent_store` | `True` | Bật parent_left/right cho tree CHA-CON |

#### 2.3. Các loại Field phổ biến

| Field | Mô tả |
|-------|-------|
| `fields.Char(string)` | Chuỗi text ngắn |
| `fields.Text()` | Chuỗi text dài (nhiều dòng) |
| `fields.Boolean(default=True)` | True/False |
| `fields.Integer()` | Số nguyên |
| `fields.Float()` | Số thập phân |
| `fields.Date()` | Ngày tháng |
| `fields.Datetime()` | Ngày giờ |
| `fields.Many2one('res.partner')` | Quan hệ N-1 (FK) |
| `fields.One2many('model.x', 'field_id')` | Quan hệ 1-N |
| `fields.Many2many('model.x')` | Quan hệ N-N |
| `fields.Selection([('a','A'), ('b','B')])` | Dropdown chọn |
| `fields.Html()` | Nội dung HTML |
| `fields.Binary()` | File nhị phân |
| `fields.Reference()` | Tham chiếu động đến model |

#### 2.4. Many2one chi tiết

`Many2one` là quan hệ **N-1**: nhiều record trỏ về 1 record khác.

```python
partner_id = fields.Many2one(
    'res.partner',                    # comodel_name (bắt buộc)
    string='Người tạo',
    required=True,
    index=True,                       # tạo index DB
    ondelete='restrict',              # hành vi khi xóa cha
    domain=[('is_company', '=', True)], # lọc dropdown
    tracking=True,
)
```

**4 giá trị của `ondelete`:**

| Giá trị | Hành vi |
|---------|---------|
| `restrict` | Lỗi nếu có record con đang trỏ (CẤM xóa) |
| `cascade` | Xóa record con theo |
| `set null` | Record con set NULL |
| `set default` | Set về giá trị mặc định |

---

### 3. Các bảng trong Odoo Database

Odoo có 3 loại bảng:

```
┌──────────────────────────────────────────┐
│  METADATA TABLES  (ir.*)                 │
│  → Odoo tự quản lý, lưu cấu hình hệ thống│
│  Ví dụ: ir_actions_act_window, ir_ui_view│
├──────────────────────────────────────────┤
│  BUSINESS TABLES                         │
│  → Developer tạo, lưu dữ liệu nghiệp vụ  │
│  Ví dụ: poll_question, sale_order        │
├──────────────────────────────────────────┤
│  TECHNICAL TABLES                        │
│  → Odoo tạo tự động cho hệ thống         │
│  Ví dụ: res_users, res_groups            │
└──────────────────────────────────────────┘
```

**Bảng `poll_question` trong PostgreSQL:**

| Column | Type | Ý nghĩa |
|--------|------|---------|
| `id` | BIGSERIAL | Primary key |
| `create_uid` | INTEGER | Người tạo |
| `create_date` | TIMESTAMP | Thời điểm tạo |
| `write_uid` | INTEGER | Người sửa cuối |
| `write_date` | TIMESTAMP | Thời điểm sửa cuối |
| `name` | VARCHAR | Nội dung câu hỏi |
| `is_active` | BOOLEAN | Trạng thái kích hoạt |

Các cột metadata (`id`, `create_uid`, `create_date`, `write_uid`, `write_date`) Odoo tự thêm cho **mọi model**.

---

### 4. XML Views và tương tác với Database

#### 4.1. Luồng hoàn chỉnh

```
User click menu
    │
    ▼
[1] Menu lấy action (ir_ui_menu.action)
    │
    ▼
[2] Action gọi model (ir_actions_act_window.res_model)
    │
    ▼
[3] ORM query bảng business (poll_question)
    │
    ▼
[4] ORM đọc view definition (ir_ui_view.arch)
    │
    ▼
[5] Render View với dữ liệu → Browser
    │
    ▼
User edit → Save
    │
    ▼
ORM write() → UPDATE poll_question → Database
```

#### 4.2. Các thẻ XML trong `views.xml`

**`<record>` — INSERT/UPDATE vào ir.* tables:**

| Thuộc tính | Ý nghĩa |
|-----------|---------|
| `id` | External ID — dùng để tham chiếu từ chỗ khác |
| `model` | Model ir.* cần INSERT vào |

```xml
<record id="view_poll_question_form" model="ir.ui.view">
  <field name="name">poll.question.form</field>
  <field name="model">poll.question</field>
  <field name="arch" type="xml">
    <form string="Câu hỏi">
      <sheet>
        <group>
          <field name="name"/>
          <field name="is_active"/>
        </group>
      </sheet>
    </form>
  </field>
</record>
```

→ INSERT vào bảng `ir_ui_view`, cột `arch` lưu toàn bộ XML dạng text.

**`<field>` trong `<record>`:**
- Mỗi `<field name="xxx">` = set giá trị cho cột `xxx` trong ir.* table.

**`<field>` trong `<arch>`:**
- Không INSERT gì, chỉ hướng dẫn ORM đọc field đó từ business table.

**`<menuitem>` — Tạo menu:**

```xml
<menuitem id="menu_poll_root" name="Khảo sát (Poll)" sequence="10"/>
<menuitem id="menu_poll_question"
           name="Câu hỏi"
           parent="menu_poll_root"
           action="action_poll_question"/>
```

→ INSERT vào bảng `ir_ui_menu`. Thuộc tính `action` link menu đến action.

**Thẻ layout (chỉ hiển thị, không ảnh hưởng DB):**

| Thẻ | Vai trò |
|-----|---------|
| `<form>` | Container form view |
| `<tree>` | Container list/table view |
| `<sheet>` | Wrapper đẹp cho form |
| `<group>` | Chia cột, nhóm fields |

#### 4.3. Các thẻ khác trong Odoo XML

| Thẻ | Model (nếu là record) | Ý nghĩa |
|------|----------------------|---------|
| `<record model="ir.ui.view">` | `ir.ui.view` | View definition |
| `<record model="ir.actions.act_window">` | `ir.actions.act_window` | Action mở cửa sổ |
| `<record model="ir.actions.server">` | `ir.actions.server` | Action gọi Python method |
| `<record model="ir.actions.report">` | `ir.actions.report` | Action in báo cáo |
| `<record model="ir.rule">` | `ir.rule` | Record rule (phân quyền) |
| `<record model="ir.filters">` | `ir.filters` | Saved filter |
| `<menuitem>` | — (mặc định) | Menu item |
| `<template>` (QWeb) | `ir.ui.view` (type=qweb) | Web template |
| `<search>` | `ir.ui.view` (type=search) | Search view |
| `<kanban>` | `ir.ui.view` (type=kanban) | Kanban view |

#### 4.4. Các thẻ layout thường dùng trong Form/Tree

| Thẻ | Ý nghĩa |
|------|---------|
| `<notebook>` + `<page>` | Tab trong form |
| `<header>` | Thanh header trên form |
| `<separator>` | Đường kẻ ngang chia nhóm |
| `<divider>` | Dòng kẻ |
| `<newline>` | Xuống dòng mới |

---

### 5. Security (`ir.model.access.csv`)

File phân quyền truy cập cho model:

```
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_poll_question,poll.question,model_poll_question,base.group_user,1,1,1,1
```

| Cột | Giá trị trong poll | Ý nghĩa |
|-----|--------------------|---------|
| `id` | `access_poll_question` | External ID |
| `name` | `poll.question` | Tên quyền |
| `model_id:id` | `model_poll_question` | Model được cấp quyền |
| `group_id:id` | `base.group_user` | Nhóm được cấp quyền |
| `perm_read` | `1` | Cho phép đọc |
| `perm_write` | `1` | Cho phép sửa |
| `perm_create` | `1` | Cho phép tạo |
| `perm_unlink` | `1` | Cho phép xóa |

`base.group_user` = tất cả user đã đăng nhập. Muốn giới hạn hơn → tạo group riêng.

---

### 6. Manifest (`__manifest__.py`)

```python
{
    'name': "Hệ thống khảo sát ( Poll )",
    'summary': "Quản lý câu hỏi khảo sát",
    'depends': ['base'],                          # Module cần có trước
    'application': True,                           # Hiện trong app list
    'data': [                                      # Load khi cài bình thường
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    'demo': [                                      # Load khi cài với demo data
        'demo/demo.xml',
    ],
}
```

**Thứ tự load trong `data`**: quan trọng. File nào tham chiếu file khác phải load SAU file được tham chiếu.

---

### 7. Ánh xạ Module Poll — Kiến thức đã học

| File | Kiến thức áp dụng |
|------|-------------------|
| `models.py` | `_name`, field `name`, field `is_active`, ORM |
| `views.xml` | `<record>`, `<field>`, `<form>`, `<tree>`, `<menuitem>`, `model=ir.ui.view`, `model=ir.actions.act_window` |
| `ir.model.access.csv` | Phân quyền CRUD cho `poll.question` |
| `__manifest__.py` | Metadata, `depends`, `data`, `demo` |

---

### 8. Kết quả đạt được

- Nhận diện được cách Odoo ORM tương tác với PostgreSQL giống ý tưởng với EF core trong .Net
- Cấu trúc model, các loại field và thuộc tính class
- Luồng View → Action → Model → Database
- Phân biệt được ir.* (metadata) vs business tables vs technical tables
- Biết cách dùng XML để khai báo view, action, menu
- Cơ chế phân quyền qua `ir.model.access.csv`

## Ngày 3: Model Inheritance, Computed Fields, One2many, và Transient Models (Wizard)

### 1. Tóm tắt ngày 3

Ngày này tập trung vào **các kỹ thuật model nâng cao** để xây dựng logic nghiệp vụ phức tạp:

- **Model Inheritance**: Kế thừa và mở rộng thêm fields
- **Computed Fields**: Fields tính toán tự động (@api.depends)
- **Write Override**: Can thiệp vào quá trình lưu dữ liệu
- **One2many Relationships**: Quan hệ 1-N chi tiết
- **Transient Models**: Wizard (PopUp) import dữ liệu
- **Excel Import**: Đọc file Excel, validate, tạo bulk records
- **Context & Command API**: Truyền dữ liệu qua action

---

### 2. Model Inheritance (_inherit)

#### 2.1. Khái niệm

**Inheritance** cho phép kế thừa từ model hiện có và **mở rộng thêm fields/methods** mà không sửa code gốc.

**3 cách kế thừa:**

| Loại | Cú pháp | Ý nghĩa |
|------|---------|---------|
| **Kế thừa bảng** | `_inherit = 'parent.model'` (không có `_name` mới) | Thêm fields vào cùng bảng của parent |
| **Kế thừa prototype** | `_inherit = 'parent.model'` + `_name = 'child.model'` | Tạo bảng mới + kế thừa fields từ parent |
| **Mixin** | `_name = 'parent.model'` nhiều lần | Kế thừa từ 1+ model khác |

#### 2.2. Ví dụ: CrmLeadExtend

```python
class CrmLeadExtend(models.Model):
    _name = 'crm.lead'  # ← TÊN GIỐNG MODEL GỐC
    _inherit = 'crm.lead'

    # KHÔNG tạo bảng mới, thêm vào bảng crm_lead
    request_ids = fields.One2many(...)
    total_request_qty = fields.Float(...)
```

**Kết quả:** Bảng `crm_lead` được mở rộng với 2 fields mới mà không thay đổi code Odoo gốc.

---

### 3. Computed Fields (@api.depends)

#### 3.1. Khái niệm

**Computed fields** là fields **không lưu trong DB** (mặc định), được **tính toán real-time** từ fields khác.

```python
total_value = fields.Float(
    string='Giá trị',
    compute='_compute_total_value',
    store=True,  # ← Lưu vào DB khi lưu record
    help='qty * unit_price'
)

@api.depends('qty', 'unit_price')
def _compute_total_value(self):
    for record in self:
        record.total_value = record.qty * record.unit_price
```

**`store=True`:** Nếu True → lưu vào DB + lập index. Nếu False → tính mỗi lần gọi (rất chậm).

#### 3.2. Luồng tự động

Ví dụ trong `CustomerRequest`:

```python
# Field 1: product_id (user nhập)
product_id = fields.Many2one('product.product')

# Field 2: unit_price (tính từ product_id.lst_price)
@api.depends('product_id')
def _compute_unit_price(self):
    for record in self:
        if record.product_id:
            record.unit_price = record.product_id.lst_price

# Field 3: total_value (tính từ qty, unit_price)
@api.depends('qty', 'unit_price')
def _compute_total_value(self):
    for record in self:
        record.total_value = record.qty * record.unit_price
```

**Luồng:**
1. User nhập `product_id` + `qty`
2. Odoo trigger `_compute_unit_price()` → set `unit_price`
3. Odoo trigger `_compute_total_value()` → set `total_value`
4. User save → mọi cái lưu vào DB

#### 3.3. Lỗi thường gặp

```python
# ❌ SAI: Quên list để @api.depends trigger
@api.depends('request_ids')
def _compute_total(self):
    for record in self:
        record.total = sum(...)  # Nếu items trong request_ids thay đổi, KO trigger

# ✅ ĐÚNG:
@api.depends('request_ids.total_value')  # ← Theo dõi field trong related records
def _compute_total(self):
    for record in self:
        record.total = sum(req.total_value for req in record.request_ids)
```

---

### 4. Write Method Override

#### 4.1. Khái niệm

Khi user **save form** → Odoo gọi `write()` method. Có thể **override** để:
- Validate logic phức tạp
- Cập nhật dữ liệu connect
- Ngăn chặn thay đổi không hợp lệ

#### 4.2. Ví dụ

```python
def write(self, vals):
    if 'request_ids' in vals:  # ← Nếu user cố sửa request_ids
        for record in self:
            # Kiểm tra xem có thể sửa không
            if record.type == 'opportunity' and record.probability != 0:
                raise ValidationError(
                    'Không thể sửa nhu cầu khi đã qua giai đoạn mới'
                )
    
    return super().write(vals)  # ← Tiếp tục lưu bình thường
```

**Luồng:**
1. User thay đổi form, click Save
2. Odoo gọi `write({'request_ids': Command...})`
3. Custom logic kiểm tra
4. Nếu OK → `super().write()` để lưu DB
5. Nếu lỗi → raise ValidationError, không lưu

---

### 5. One2many Relationships

#### 5.1. Khái niệm

**One2many (1-N):** 1 parent record có NHIỀU child records.

| Chiều | Tên | Loại | Ví dụ |
|-------|-----|------|-------|
| Parent → Child | `parent_ids` | `One2many` | CRM Lead (1) → Requests (N) |
| Child → Parent | `parent_id` | `Many2one` | Request (N) → Lead (1) |

**Khai báo:**

**Parent model:**
```python
class CrmLead(models.Model):
    _inherit = 'crm.lead'
    
    request_ids = fields.One2many(
        comodel_name='crm.customer.request',
        inverse_name='opportunity_id',  # ← Field Many2one ở child
        string='Nhu cầu của KH'
    )
```

**Child model:**
```python
class CustomerRequest(models.Model):
    _name = 'crm.customer.request'
    
    opportunity_id = fields.Many2one(
        comodel_name='crm.lead',
        required=True,
        ondelete='cascade'  # ← Xóa Opportunity → xóa requests
    )
```

**Odoo tự động sync:**
- Khi thêm request mới với `opportunity_id` → tự thêm vào parent's `request_ids`
- Khi xóa opportunity → tất cả requests cũng xóa (cascade)

#### 5.2. Tính tổng từ One2many

```python
# CrmLeadExtend model
total_request_qty = fields.Float(
    compute='_compute_total_request_qty',
    store=True,
    help='Tổng số lượng sản phẩm từ tất cả nhu cầu'
)

@api.depends('request_ids.qty')
def _compute_total_request_qty(self):
    for record in self:
        record.total_request_qty = sum(
            req.qty for req in record.request_ids
        )
```

---

### 6. Transient Models (Wizard)

#### 6.1. Khái niệm

**Transient Model** = Model **tạm thời**, dùng để tạo **Wizard (PopUp)** nhập dữ liệu.

Các đặc điểm:
- `_transient = True` → Odoo tự xóa sau 7 ngày
- Không có bảng vĩnh viễn
- Được tạo cho 1 user session
- Dùng cho import, preview, confirm,...

#### 6.2. Ví dụ: CustomerRequestImportWizard

```python
class CustomerRequestImportWizard(models.TransientModel):
    _name = 'crm.customer.request.import.wizard'
    _description = 'Wizard import nhu cầu từ Excel'

    import_file = fields.Binary(
        string='File Excel',
        required=True,
        help='File .xlsx chứa dữ liệu nhu cầu'
    )

    def action_import(self):
        # [1] Lấy parent record từ context
        active_id = self.env.context.get('active_id')
        opportunity = self.env['crm.lead'].browse(active_id)

        # [2] Parse Excel
        rows = self._parse_excel(self.import_file)

        # [3] Validate + tạo records
        self.env['crm.customer.request'].create(requests_to_create)

        # [4] Hiển thị notification
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Import thành công',
                'message': f'Đã tạo {len(requests_to_create)} nhu cầu.',
            }
        }
```

**Qui trình:**
1. User click button "Import từ Excel" trên form Opportunity
2. Odoo mở PopUp (Wizard form)
3. User chọn file Excel, click "Import"
4. `action_import()` được gọi
5. Validate + tạo bulk records
6. Đóng PopUp, hiển thị notification

---

### 7. Excel Import & Validation

#### 7.1. Đọc file Excel

```python
def _parse_excel(self, file_content):
    import openpyxl
    
    # [1] Decode từ Base64 (Odoo lưu binary files dạng base64)
    wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(file_content)))
    ws = wb.active
    
    # [2] Lấy headers (row 1)
    headers = [cell.value for cell in ws[1]]
    
    # [3] Iterate rows từ row 2
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not any(cell for cell in row):  # Skip empty rows
            continue
        
        record = dict(zip(headers, row))
        records.append({
            'product_code': record.get('Mã sản phẩm'),
            'qty': record.get('Số lượng', 1),
            'date_str': record.get('Ngày'),
        })
    
    return records
```

#### 7.2. Validation + Error tracking

```python
errors = []

for row_data in rows:
    # Kiểm tra product tồn tại
    product = self.env['product.product'].search(
        [('default_code', '=', str(row_data['product_code']))],
        limit=1
    )
    
    if not product:
        errors.append(
            f"Dòng {row_data['row']}: Không tìm thấy "
            f"sản phẩm '{row_data['product_code']}'"
        )
        continue  # ← Skip row lỗi, kiểm tra rows tiếp

# Nếu có lỗi, raise hết cùng lúc
if errors:
    raise UserError('\n'.join(errors))
```

**Tại sao không `raise` ngay khi lỗi?**
→ Để **collect hết errors** từ mọi rows, user thấy toàn bộ vấn đề 1 lần → fix 1 lần, thay vì fix dần.

---

### 8. Context & Command API

#### 8.1. Context

**Context** = từ điển dùng để **truyền dữ liệu** giữa các actions/wizards.

```python
# Trong wizard action_import():
return {
    'context': {'default_opportunity_id': self.id}
}
```

**Wizard nhận context:**
```python
def action_import_requests(self):
    return {
        'context': {'default_opportunity_id': self.id}
    }
    # ← Khi wizard mở, field opportunity_id tự fill giá trị này
```

#### 8.2. Command API

**Command** dùng để tạo/sửa/xóa records **liên kết** trong action.

```python
from odoo.fields import Command

quotation_context = {}
for req in self.request_ids:
    if req.product_id:
        order_lines.append(Command.create({
            'product_id': req.product_id.id,
            'product_uom_qty': req.qty,
        }))

quotation_context['default_order_line'] = order_lines
```

**Các Command phổ biến:**

| Command | Ý nghĩa |
|---------|---------|
| `Command.create(vals)` | Tạo record mới trong related field |
| `Command.update(id, vals)` | Sửa record có `id` |
| `Command.delete(id)` | Xóa record có `id` |
| `Command.link(id)` | Link record có `id` tới parent |
| `Command.unlink(id)` | Unlink record |
| `Command.clear()` | Xóa tất cả |

---

### 9. Custom Actions trong Model

#### 9.1. action_new_quotation()

```python
def action_new_quotation(self):
    self.ensure_one()  # ← Chỉ được gọi trên 1 record
    
    # [1] Lấy action template từ Odoo (sale_crm)
    action = self.env["ir.actions.actions"]._for_xml_id(
        "sale_crm.sale_action_quotation_new"
    )
    
    # [2] Chuẩn bị context cho quotation form
    quotation_context = self._prepare_opportunity_quotation_context()
    
    # [3] Xây dựng order_lines từ requests
    order_lines = []
    for req in self.request_ids:
        if req.product_id:
            order_lines.append(Command.create({
                'product_id': req.product_id.id,
                'product_uom_qty': req.qty,
            }))
    
    # [4] Đặt default values
    quotation_context['default_order_line'] = order_lines
    quotation_context['search_default_opportunity_id'] = self.id
    
    # [5] Cập nhật action context + return
    action['context'] = quotation_context
    return action
```

**Lợi ích:**
- User click button → Sales order form tự fill sản phẩm + số lượng từ requests
- Tiết kiệm thời gian không phải nhập lại

#### 9.2. action_import_requests()

```python
def action_import_requests(self):
    self.ensure_one()
    return {
        'name': 'Import nhu cầu từ Excel',
        'type': 'ir.actions.act_window',
        'res_model': 'crm.customer.request.import.wizard',
        'view_mode': 'form',
        'target': 'new',  # ← PopUp mode
        'context': {'default_opportunity_id': self.id}
    }
```

**`target='new'`** = mở dạng PopUp modal, không full screen.

---

### 10. Các lỗi phổ biến & cách fix

| Vấn đề | Nguyên nhân | Fix |
|--------|-----------|-----|
| Computed field không update | Quên `@api.depends` hoặc list sai field | Thêm `@api.depends('field_name')` |
| One2many không sync | Quên `inverse_name` | Thêm `inverse_name='parent_id'` vào Many2one |
| Wizard không nhận context | Quân context dict structure | Dùng đúng format `'default_field': value` |
| Write override không trigger | Forgot `super().write()` | Phải gọi `return super().write(vals)` |
| Excel import chậm | Import 1 record/lần | Dùng `create([list of dicts])` bulk |

---

### 11. Kết quả đạt được ngày 3

✅ Kế thừa model mà không thay đổi code gốc  
✅ Tính toán fields tự động từ fields khác  
✅ Kiểm soát quá trình lưu dữ liệu qua write()  
✅ Thiết kế quan hệ 1-N (One2many) đúng cách  
✅ Tạo Wizard (PopUp) nhập dữ liệu  
✅ Đọc + validate + import file Excel bulk  
✅ Truyền dữ liệu giữa form/wizard qua context + Command API  
✅ Tạo custom actions tích hợp giữa modules

---

## Ngày 4: Module crm_customer — Kết quả

**Module quản lý nhu cầu khách hàng CRM**, tích hợp vào Odoo.

### Kết quả đạt được

**Models:**
- `crm.customer.request` — Bảng lưu nhu cầu khách hàng (sản phẩm, số lượng, ngày, mô tả)
- `crm.lead` mở rộng — Thêm tab "Nhu cầu khách hàng", computed fields tổng hợp
- `crm.customer.request.import.wizard` — Wizard popup import Excel

**Tính năng:**
- Tab "Nhu cầu khách hàng" nhúng trong form CRM Lead/Opportunity
- Computed fields: đơn giá (từ sản phẩm), tổng giá trị, tổng số lượng
- Validate: không cho sửa nhu cầu khi opportunity đã qua giai đoạn mới
- Import Excel: đọc file `.xlsx`, validate từng dòng, tạo bulk records
- Button "Tạo báo giá": tạo Sales Order từ danh sách nhu cầu
- REST API endpoint: `POST /api/crm/lead` — tạo Lead từ bên ngoài

**Security:**
- `ir.model.access.csv` cấp quyền CRUD cho `base.group_user` trên 2 models

**Views:**
- Tree/Form view cho `crm.customer.request` (edit + readonly)
- Form view mở rộng `crm.lead` (xpath mở rộng)
- Wizard form import Excel
- Menu "Quản lý nhu cầu" trong CRM menu

---