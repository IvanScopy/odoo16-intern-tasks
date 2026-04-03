# GIẢI THÍCH MODULE `crm_customer` - BÀI 1
## Quản lý nhu cầu khách hàng (CRM)

---

## MỤC ĐÍCH CỦA MODULE

> Khi sales gặp khách hàng (KH), KH có thể muốn mua nhiều sản phẩm khác nhau. Module này giúp:
> - Ghi nhận KH muốn gì (nhu cầu)
> - Tính tổng số lượng + doanh số dự kiến
> - Import nhu cầu từ file Excel (thay vì nhập tay)
> - Tạo báo giá tự động từ danh sách nhu cầu
> - API để hệ thống khác tạo Lead

---

## CẤU TRÚC THƯ MỤC

```
crm_customer/
│
├── __manifest__.py      # Khai báo module (tên, phụ thuộc, files)
├── __init__.py          # Import package
│
├── models/              # CODE PYTHON - Logic nghiệp vụ
│   ├── crm_customer_request.py     # Model nhu cầu KH
│   ├── crm_lead_inherit.py         # Mở rộng CRM Lead (thêm trường, nút)
│   └── import_wizard.py             # Wizard import Excel
│
├── views/               # GIAO DIỆN XML
│   ├── crm_customer_request_views.xml   # View danh sách nhu cầu
│   ├── crm_lead_inherit_views.xml     # View mở rộng CRM form
│   ├── import_wizard_view.xml        # View popup import
│   └── menus.xml                    # Menu điều hướng
│
├── controllers/         # API - Giao diện lập trình
│   └── controllers.py   # API tạo Lead từ bên ngoài
│
├── security/            # PHÂN QUYỀN
│   └── ir.model.access.csv  # Ai được làm gì
│
└── i18n/               # ĐA NGÔN NGỮ
    ├── vi.po            # Bản dịch tiếng Việt
    └── vi_VN.po
```

---

## LUỒNG NGHIỆP VỤ (ĐI TỪ TRÊN XUỐNG)

```
Khách hàng gặp sales
    │
    ▼
Sales tạo LEAD (Cơ hội) trong CRM
    │
    ├── Thêm nhu cầu KH:
    │     - Sản phẩm A: 10 cái
    │     - Sản phẩm B: 5 cái
    │     - Sản phẩm C: 2 cái
    │
    ├── Hệ thống tự tính:
    │     - Tổng số lượng: 17 cái
    │     - Doanh số dự kiến: 17 × giá = 50.000.000đ
    │
    ├── Import nhu cầu từ Excel (nếu có sẵn file)
    │
    └── Tạo báo giá:
          - Tự động đẩy sản phẩm + số lượng sang báo giá
```

---

## PHẦN 1: MODEL `crm.customer.request` - Bảng nhu cầu

### File: `models/crm_customer_request.py`

```python
# Dòng 1: Import thư viện
from odoo import _, models, fields, api

# Dòng 3-6: Khai báo class (model)
class CustomerRequest(models.Model):
    _name = 'crm.customer.request'         # Tên bảng trong database
    _description = 'Nhu cầu khách hàng'    # Mô tả hiển thị
    _order = 'date desc, id desc'          # Sắp xếp: ngày mới nhất lên đầu
```

### Các field (cột trong bảng):

```python
# Tên/mô tả nhu cầu - kiểu Char (text ngắn)
name = fields.Char(string='Mô tả')

# Sản phẩm - liên kết đến bảng sản phẩm
# Many2one = 1 nhu cầu CHỈ có 1 sản phẩm
product_id = fields.Many2one(
    comodel_name='product.template',  # Liên kết đến bảng product.template
    string='Sản phẩm',              # Label hiển thị
    required=True,                   # Bắt buộc phải chọn
    ondelete='restrict'              # Không xóa sản phẩm nếu đang dùng
)

# Cơ hội - liên kết đến CRM Lead
# 1 nhu cầu THUỘC VỀ 1 cơ hội (Lead/Opp)
opportunity_id = fields.Many2one(
    comodel_name='crm.lead',
    string='Cơ hội',
    required=True,
    ondelete='cascade'              # Xóa cơ hội → xóa hết nhu cầu con
    domain=[('type','=','opportunity')]  # Chỉ hiện opportunity, không phải lead
)

# Ngày tạo nhu cầu
date = fields.Date(
    string='Ngày',
    required=True,
    default=lambda self: fields.Date.today()  # Mặc định = ngày hôm nay
)

# Số lượng muốn mua
qty = fields.Float(
    string='Số lượng',
    default=1.0                      # Mặc định = 1
)

# Đơn giá - TỰ ĐỘNG lấy từ sản phẩm
unit_price = fields.Float(
    string='Đơn giá',
    compute='_compute_unit_price',  # Tự tính, không cho nhập tay
    store=True                       # Lưu vào database
)

# Thành tiền - TỰ ĐỘNG tính
total_value = fields.Float(
    string='Giá trị',
    compute='_compute_total_value',  # Tự tính
    store=True
)
```

### Computed Fields (trường tự tính):

```python
# Khi sản phẩm thay đổi → tự động lấy giá
@api.depends('product_id')
def _compute_unit_price(self):
    for record in self:
        if record.product_id:
            # Lấy giá bán (lst_price) từ sản phẩm
            record.unit_price = record.product_id.lst_price
        else:
            record.unit_price = 0.0

# Khi số lượng hoặc đơn giá thay đổi → tự tính thành tiền
@api.depends('qty', 'unit_price')
def _compute_total_value(self):
    for record in self:
        # Thành tiền = Số lượng × Đơn giá
        record.total_value = record.qty * record.unit_price
```

**Giải thích đơn giản:**
- Computed field = field mà giá trị TỰ ĐỘNG tính toán
- `store=True` = lưu vào database (để query nhanh)
- `@api.depends` = "Khi nào thì tính lại?"

---

## PHẦN 2: MỞ RỘNG `crm.lead` - Thêm trường vào CRM

### File: `models/crm_lead_inherit.py`

```python
# Dòng 1-2: Import
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from odoo.fields import Command

# Dòng 5-9: Kế thừa (extend) model crm.lead
class CrmLeadExtend(models.Model):
    _name = 'crm.lead'       # Ghi đè lên model có sẵn
    _inherit = 'crm.lead'     # Kế thừa toàn bộ field, method của crm.lead
```

### Các trường mới thêm vào CRM Lead:

```python
# Danh sách nhu cầu - 1 Lead CÓ NHIỀU nhu cầu
# One2many = ngược lại với Many2one
request_ids = fields.One2many(
    comodel_name='crm.customer.request',  # Model con
    inverse_name='opportunity_id',       # Field trong model con trỏ về cha
    string='Nhu cầu của KH'
)

# Tổng số lượng - tự tính từ tất cả nhu cầu
total_request_qty = fields.Float(
    string='Tổng số lượng',
    compute='_compute_total_request_qty',
    store=True
)

# Doanh số dự kiến - tổng thành tiền
request_total_value = fields.Float(
    string='Doanh số',
    compute='_compute_request_total_value',
    store=True
)
```

### Computed methods:

```python
# Tính tổng số lượng: sum tất cả qty trong request_ids
@api.depends('request_ids.qty')
def _compute_total_request_qty(self):
    for record in self:
        # sum(req.qty for req in record.request_ids)
        # = duyệt từng nhu cầu, lấy qty, cộng lại
        record.total_request_qty = sum(req.qty for req in record.request_ids)

# Tính doanh số: sum tất cả total_value
@api.depends('request_ids.total_value')
def _compute_request_total_value(self):
    for record in self:
        record.request_total_value = sum(req.total_value for req in record.request_ids)
```

---

## PHẦN 3: VALIDATE - Kiểm soát quyền sửa

### File: `models/crm_lead_inherit.py` - Method `write()`

```python
def write(self, vals):
    # write() = method được gọi KHI SỬA record
    # vals = dict chứa các field muốn thay đổi

    if 'request_ids' in vals:          # Có sửa nhu cầu không?
        for record in self:
            # type = 'opportunity' = đây là cơ hội (đã qualified)
            # probability != 0 = đã qua trạng thái mới
            if record.type == 'opportunity' and record.probability != 0:
                raise ValidationError('Không thể sửa nhu cầu')
                # NÉM LỖI → dừng lại, không cho sửa

    return super().write(vals)          # Gọi method gốc để thực hiện sửa
```

**Luồng hoạt động:**

```
User sửa nhu cầu trên form CRM
    │
    ▼
Gọi write() → kiểm tra:
    │
    ├── type == 'opportunity'?
    │     └── Có
    │
    ├── probability != 0? (đã qua new?)
    │     └── Có → NÉM LỖI → "Không thể sửa nhu cầu"
    │     └── Không (vẫn new) → Cho sửa
    │
    └── Gọi super().write(vals) → Lưu vào database
```

**Trong Odoo CRM:**
- `type = 'lead'` → Lead thuần (chưa qualified)
- `type = 'opportunity'` → Opportunity (đã qualified)
- `probability` = % thành công (0 = mới tạo, 100 = Won)

---

## PHẦN 4: TẠO BÁO GIÁ

### File: `models/crm_lead_inherit.py` - Method `action_new_quotation()`

```python
def action_new_quotation(self):
    # action_* = method gắn với button trên giao diện
    # Tương tự nút "Tạo báo giá" có sẵn của Odoo

    self.ensure_one()  # Đảm bảo chỉ 1 record (không chọn nhiều)

    # Bước 1: Gọi action tạo báo giá có sẵn của Odoo
    action = self.env["ir.actions.actions"]._for_xml_id(
        "sale_crm.sale_action_quotations_new"
    )

    # Bước 2: Chuẩn bị context (dữ liệu đẩy sang báo giá)
    quotation_context = self._prepare_opportunity_quotation_context()

    # Bước 3: Tạo danh sách dòng báo giá từ nhu cầu
    order_lines = []
    for req in self.request_ids:           # Duyệt từng nhu cầu
        if req.product_id:                  # Có sản phẩm?
            order_lines.append(
                Command.create({
                    'product_id': req.product_id.id,    # Đẩy sản phẩm
                    'product_uom_qty': req.qty,       # Đẩy số lượng
                })
            )

    # Bước 4: Thêm dòng báo giá vào context
    quotation_context['default_order_line'] = order_lines
    quotation_context['search_default_opportunity_id'] = self.id

    # Bước 5: Gắn context vào action và trả về
    action['context'] = quotation_context
    return action
```

**Giải thích `Command.create()`:**

Trong Odoo, để thêm dòng vào One2many field, dùng `Command`:

```python
# Thêm 1 dòng mới
Command.create({
    'field1': value1,
    'field2': value2,
})

# Xóa 1 dòng
Command.delete(line_id)

# Cập nhật 1 dòng
Command.update(line_id, {'field': new_value})

# Thay thế toàn bộ
Command.set([line1_id, line2_id])
```

---

## PHẦN 5: IMPORT TỪ EXCEL

### File: `models/import_wizard.py`

**Wizard = Popup/Dialog** — dùng để thực hiện 1 tác vụ ngắn, tạm thời.

```python
class CustomerRequestImportWizard(models.TransientModel):
    # TransientModel ≠ Model thường
    # - Tự động XÓA sau khi dùng xong
    # - Dùng cho wizard, popup

    _name = 'crm.customer.request.import.wizard'

    import_file = fields.Binary(
        string='File Excel',
        required=True
    )
    import_filename = fields.Char(string='Filename')
```

### Luồng import:

```python
def action_import(self):
    # 1. Kiểm tra file
    if not self.import_file:
        raise UserError('Vui lòng chọn file Excel')

    # 2. Lấy Opportunity đang mở
    active_id = self.env.context.get('active_id')   # ID từ context
    opportunity = self.env['crm.lead'].browse(active_id)

    # 3. Validate: chỉ import khi còn ở trạng thái mới
    if opportunity.type == 'opportunity' and opportunity.probability != 0:
        raise UserError('Không thể import khi đã qua trạng thái mới!')

    # 4. Đọc file Excel
    rows = self._parse_excel(self.import_file)

    # 5. Xử lý từng dòng
    for row_data in rows:
        # Tìm sản phẩm theo mã
        product = self.env['product.template'].search([
            ('default_code', '=', row_data['product_code'])
        ], limit=1)

        # Tạo nhu cầu
        self.env['crm.customer.request'].create({
            'opportunity_id': opportunity.id,
            'product_id': product.id,
            'qty': row_data['qty'],
            'date': row_data['date'],
        })

    # 6. Thông báo thành công
    return {
        'type': 'ir.actions.client',
        'tag': 'display_notification',
        'params': {
            'title': 'Import thành công',
            'message': 'Đã tạo 5 nhu cầu.',
        }
    }
```

### Template Excel:

```
| Mã sản phẩm | Số lượng | Ngày       | Mô tả     |
|-------------|----------|------------|-----------|
| PROD001     | 10       | 2026-04-01| Khẩn      |
| PROD002     | 5        | 2026-04-05| Bình thường|
```

---

## PHẦN 6: API TẠO LEAD

### File: `controllers/controllers.py`

**Controller = Giao diện để hệ thống BÊN NGOÀI gọi vào Odoo.**

```python
from odoo import http

class CrmLeadApi(http.Controller):

    # Định nghĩa API endpoint
    @http.route('/api/crm/lead',      # URL endpoint
                type='json',           # Dữ liệu dạng JSON
                auth='user',           # Phải đăng nhập mới gọi được
                methods=['POST'],      # Phương thức POST (tạo mới)
                csrf=False)            # Tắt CSRF (vì API)
    def create_lead(self, **kwargs):
        json_data = http.request.jsonrequest  # Lấy data từ request

        # 1. Validate
        errors = []
        if not json_data.get('partner_name'):
            errors.append('partner_name là bắt buộc')
        if not json_data.get('email_from'):
            errors.append('email_from là bắt buộc')

        # 2. Tạo Lead
        lead_vals = {
            'name': json_data.get('partner_name'),
            'type': 'lead',
            'email_from': json_data.get('email_from'),
            'phone': json_data.get('phone', ''),
            'description': json_data.get('description', ''),
        }
        lead = request.env['crm.lead'].sudo().create(lead_vals)

        # 3. Tạo nhu cầu (nếu có)
        for req in json_data.get('requests', []):
            product = request.env['product.template'].search([
                ('default_code', '=', req.get('product_code'))
            ], limit=1)

            request.env['crm.customer.request'].sudo().create({
                'opportunity_id': lead.id,
                'product_id': product.id,
                'qty': req.get('qty', 1.0),
            })

        # 4. Trả về kết quả
        return {
            'success': True,
            'lead_id': lead.id,
            'message': 'Lead được tạo thành công',
        }
```

### Cách gọi API:

```bash
curl -X POST http://localhost:8069/api/crm/lead \
  -H "Content-Type: application/json" \
  -d '{
    "partner_name": "Công ty ABC",
    "email_from": "contact@abc.com",
    "phone": "0909123456",
    "description": "Khách hàng tiềm năng",
    "requests": [
      {"product_code": "PROD001", "qty": 10},
      {"product_code": "PROD002", "qty": 5}
    ]
  }'
```

---

## PHẦN 7: XML VIEW - Giao diện

### View cho `crm.customer.request`

```xml
<!-- Tree view - DANH SÁCH (bảng) -->
<record id="view_crm_customer_request_tree_readonly" model="ir.ui.view">
    <field name="model">crm.customer.request</field>
    <field name="arch" type="xml">
        <tree create="false" edit="false" delete="false">
            <!-- create/edit/delete="false" = KHÔNG cho thêm/sửa/xóa -->
            <field name="product_id"/>
            <field name="date"/>
            <field name="qty"/>
            <field name="unit_price"/>
            <field name="total_value"/>
        </tree>
    </field>
</record>
```

### View mở rộng CRM Lead

```xml
<!-- Inherit view crm.lead có sẵn -->
<record id="view_crm_lead_form_inherit_requests" model="ir.ui.view">
    <field name="model">crm.lead</field>
    <field name="inherit_id" ref="crm.crm_lead_view_form"/>
    <!-- ref="crm.crm_lead_view_form" = ID view gốc muốn inherit -->

    <field name="arch" type="xml">
        <!-- Chèn page mới vào notebook (tab) -->
        <xpath expr="//notebook" position="inside">
            <page name="customer_requests" string="Nhu cầu khách hàng">
                <!-- Nút Import Excel -->
                <button name="%(action_crm_customer_request_import_wizard)d"
                        type="action" string="Import Excel"/>

                <!-- Danh sách nhu cầu (editable) -->
                <field name="request_ids" mode="tree">
                    <tree create="true" delete="true" edit="true">
                        <field name="product_id" readonly="1"/>
                        <!-- readonly="1" = chỉ xem, không sửa -->
                        <field name="date"/>
                        <field name="qty"/>
                    </tree>
                </field>

                <!-- Tổng hợp -->
                <group string="Tổng hợp">
                    <field name="total_request_qty" readonly="1"/>
                    <field name="request_total_value" readonly="1"/>
                </group>
            </page>
        </xpath>
    </field>
</record>
```

### Import Wizard View

```xml
<!-- Popup/Modal dialog -->
<record id="view_crm_customer_request_import_wizard" model="ir.ui.view">
    <field name="arch" type="xml">
        <form string="Import nhu cầu từ Excel">
            <group>
                <!-- Upload file -->
                <field name="import_file" widget="binary"
                       filename="import_filename"/>
                <field name="import_filename" invisible="1"/>

                <!-- Hướng dẫn -->
                <p>Hướng dẫn:
                   - File: .xlsx
                   - Cột: Mã sản phẩm, Số lượng, Ngày, Mô tả
                </p>
            </group>

            <footer>
                <button name="action_import" string="Import" type="object"
                        class="oe_highlight"/>
                <button string="Hủy" special="cancel"/>
            </footer>
        </form>
    </field>
</record>
```

---

## TÓM TẮT NHANH

### Mỗi file làm gì?

| File | Chức năng |
|---|---|
| `crm_customer_request.py` | Định nghĩa bảng "Nhu cầu KH" |
| `crm_lead_inherit.py` | Thêm trường + nút vào CRM Lead |
| `import_wizard.py` | Popup nhập nhu cầu từ Excel |
| `controllers.py` | API để hệ thống khác tạo Lead |
| XML views | Giao diện hiển thị trên trình duyệt |

### Mối quan hệ giữa các model:

```
crm.lead (1)─────────────(N) crm.customer.request
     │                              │
     │ One2many                     │ Many2one
     │                              │
     │                    product.template
                                    │
                                    Many2one
```

### Các loại field:

| Loại | Ví dụ | Ý nghĩa |
|---|---|---|
| `Char` | name | Text ngắn |
| `Text` | description | Text dài, nhiều dòng |
| `Integer` | id | Số nguyên |
| `Float` | qty, price | Số thập phân |
| `Boolean` | active | True/False |
| `Date` | date | Ngày tháng |
| `Datetime` | create_date | Ngày + giờ |
| `Many2one` | product_id | Liên kết đến 1 record |
| `One2many` | request_ids | 1 record CÓ NHIỀU record con |
| `Many2many` | tag_ids | Nhiều-nhiều |
| `Computed` | total_value | Tự tính toán |

---

## CÂU HỎI THƯỜNG GẶP

**Q: Tại sao dùng `product.template` thay vì `product.product`?**
A: `product.template` = sản phẩm gốc. `product.product` = biến thể (size M/L, màu đỏ/xanh). Spec yêu cầu `product.template` để chọn sản phẩm tổng.

**Q: ` TransientModel` khác `Model` chỗ nào?**
A: `TransientModel` tự xóa sau khi dùng xong. Dùng cho wizard/popup. `Model` lưu vĩnh viễn.

**Q: `@api.depends` là gì?**
A: Decorator = "Khi các field này thay đổi → tính lại method này". Ví dụ: `@api.depends('qty', 'price')` = "Khi qty hoặc price đổi → tính lại total".

**Q: `Command.create()` để làm gì?**
A: Odoo dùng Command để thêm/sửa/xóa dòng trong One2many field. Thay vì trực tiếp tạo record con, ta gửi Command.

**Q: `auth='user'` trong API là gì?**
A: Yêu cầu phải đăng nhập Odoo mới gọi được API. `auth='public'` = ai cũng gọi được (không bảo mật).
