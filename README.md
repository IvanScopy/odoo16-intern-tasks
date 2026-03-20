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