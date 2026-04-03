# GIẢI THÍCH MODULE `purchase_request_custom` - BÀI 2
## Quản lý yêu cầu mua hàng nội bộ

---

## MỤC ĐÍCH CỦA MODULE

> Khi nhân viên muốn mua đồ cho công ty, phải làm phiếu yêu cầu mua hàng. Module này giúp:
> - Tạo phiếu yêu cầu (DRAFT)
> - Gửi lên quản lý duyệt (WAIT)
> - Quản lý DUYỆT hoặc TỪ CHỐI (APPROVED/CANCEL)
> - Xuất phiếu ra file Excel
> - Phân quyền: User tạo phiếu, Manager duyệt

---

## LUỒNG NGHIỆP VỤ

```
┌─────────────┐
│   DRAFT     │ ← Nhân viên tạo phiếu mới
│  (Dự thảo)  │
└──────┬──────┘
       │ Click "Trình phê duyệt"
       ▼
┌─────────────┐
│    WAIT     │ ← Đang chờ quản lý duyệt
│(Chờ duyệt)  │
└──────┬──────┘
       │
       ├── Click "Quay lại" ──→ DRAFT (về dự thảo)
       │
       ├── Manager click "Phê duyệt" ──→ APPROVED ✓
       │
       └── Manager click "Từ chối" ──→ CANCEL ✗
                              │
                              │ Nhập lý do từ chối
                              ▼
                       Xuất Excel
```

---

## CẤU TRÚC THƯ MỤC

```
purchase_request_custom/
│
├── __manifest__.py      # Khai báo module
├── models/             # CODE PYTHON - Logic
│   ├── purchase_request.py          # Model phiếu yêu cầu
│   ├── purchase_request_line.py      # Model dòng sản phẩm
│   └── purchase_request_reject_wizard.py  # Popup từ chối
│
├── views/              # GIAO DIỆN XML
│   ├── purchase_request_views.xml        # Form + Tree chính
│   ├── purchase_request_line_views.xml   # Tree readonly
│   ├── purchase_request_menu_views.xml   # Menu + Actions
│   └── purchase_request_reject_wizard_views.xml  # Popup
│
├── security/           # PHÂN QUYỀN
│   ├── ir.model.access.csv        # Ai được làm gì (CRUD)
│   └── purchase_request_security.xml  # User chỉ thấy phiếu của mình
│
├── data/               # DỮ LIỆU
│   └── ir_sequence_pr.xml   # Sequence: PR00001, PR00002...
│
└── i18n/              # ĐA NGÔN NGỮ
    ├── vi.po
    └── vi_VN.po
```

---

## PHẦN 1: MODEL PHIẾU YÊU CẦU

### File: `models/purchase_request.py`

```python
from odoo import _, models, fields, api
from odoo.exceptions import UserError
```

### Khai báo class:

```python
class PurchaseRequest(models.Model):
    _name = 'purchase.request'          # Tên model
    _description = 'Purchase Request'
    _order = 'date desc, id desc'      # Sắp xếp: ngày mới → cũ
```

### Các field (cột):

```python
# Số phiếu - tự động sinh PR00001, PR00002...
name = fields.Char(
    string='Request Number',
    readonly=True,                  # Không cho sửa tay
    default=lambda self: _('New'),  # Mặc định = 'New'
)

# Phòng ban - liên kết đến HR
department_id = fields.Many2one(
    comodel_name='hr.department',
    string='Department',
    required=True,
    default=lambda self: self.env.user.employee_ids[:1].department_id
    # Mặc định = phòng ban của user đang login
)

# Người yêu cầu - liên kết đến User
request_id = fields.Many2one(
    comodel_name='res.users',
    string='Requester',
    required=True,
    default=lambda self: self.env.user  # Mặc định = user đang login
)

# Người phê duyệt
approver_id = fields.Many2one(
    comodel_name='res.users',
    string='Approver'
)

# Ngày yêu cầu
date = fields.Date(
    string='Request Date',
    required=True,
    default=lambda self: fields.Date.today()  # Mặc định = hôm nay
)

# Trạng thái - dropdown chọn
state = fields.Selection([
    ('draft', 'Draft'),        # Dự thảo
    ('wait', 'Waiting Approval'),  # Chờ duyệt
    ('approved', 'Approved'),   # Đã duyệt
    ('cancel', 'Rejected'),     # Từ chối
], default='draft')

# Chi tiết sản phẩm - 1 phiếu CÓ NHIỀU dòng
request_line_ids = fields.One2many(
    comodel_name='purchase.request.line',  # Model dòng
    inverse_name='request_id',   # Trỏ về field request_id trong model dòng
)

# Tổng số lượng - tự tính
total_qty = fields.Float(
    compute='_compute_totals',
    store=True
)

# Tổng tiền - tự tính
total_amount = fields.Float(
    compute='_compute_totals',
    store=True
)
```

---

## PHẦN 2: CÁC METHOD XỬ LÝ NGHIỆP VỤ

### Tạo số phiếu tự động (create):

```python
@api.model
def create(self, vals):
    # create() = gọi khi TẠO MỚI 1 phiếu
    # vals = dict chứa data nhập vào form

    if vals.get('name', 'New') == 'New' or not vals.get('name'):
        # Nếu name = 'New' (mặc định)
        # → Gán số phiếu mới
        vals['name'] = self.env['ir.sequence'].next_by_code(
            'purchase_request_seq'
        ) or 'PR00001'
        # ir.sequence = bảng lưu số tự tăng
        # .next_by_code('purchase_request_seq') → PR00001, PR00002...

    return super().create(vals)
    # super().create() = gọi method gốc để tạo record
```

### Tính tổng (computed):

```python
@api.depends('request_line_ids.qty', 'request_line_ids.total')
def _compute_totals(self):
    # @api.depends = "Hãy tính lại KHI request_line_ids thay đổi"

    for rec in self:
        # rec = từng phiếu
        rec.total_qty = sum(line.qty for line in rec.request_line_ids)
        # sum(...) = cộng tất cả qty trong các dòng
        # Ví dụ: [5, 10, 3] → 18

        rec.total_amount = sum(line.total for line in rec.request_line_ids)
        # total = qty × price_unit (trong model line)
```

### Gửi yêu cầu (submit):

```python
def action_submit(self):
    # Gắn với button "Trình phê duyệt"

    for rec in self:
        if rec.state != 'draft':
            # Nếu không phải draft → không gửi được
            raise UserError('Chỉ gửi được từ trạng thái Dự thảo.')

        if not rec.request_line_ids:
            # Nếu không có dòng sản phẩm nào
            raise UserError('Phải thêm ít nhất 1 sản phẩm.')

        rec.state = 'wait'  # Chuyển sang "Chờ duyệt"
```

### Phê duyệt:

```python
def action_approve(self):
    # Gắn với button "Phê duyệt" (CHỈ Manager)

    for rec in self:
        # Kiểm tra: có phải Manager không?
        if not self.env.user.has_group(
            'purchase_request_custom.group_manager'
        ):
            raise UserError('Chỉ quản lý mới được phê duyệt.')

        if rec.state != 'wait':
            raise UserError('Chỉ phê duyệt được khi đang chờ.')

        rec.state = 'approved'           # Duyệt
        rec.date_approve = fields.Date.today()  # Ghi ngày duyệt
```

### Từ chối:

```python
def action_reject(self):
    # Gắn với button "Từ chối"

    for rec in self:
        if not self.env.user.has_group(
            'purchase_request_custom.group_manager'
        ):
            raise UserError('Chỉ quản lý mới được từ chối.')

        if rec.state != 'wait':
            raise UserError('Chỉ từ chối được khi đang chờ.')

    # TRẢ VỀ DICT = MỞ POPUP
    return {
        'name': 'Từ chối yêu cầu',     # Tiêu đề popup
        'type': 'ir.actions.act_window',  # Loại action
        'res_model': 'purchase.request.reject.wizard',  # Model popup
        'view_mode': 'form',
        'target': 'new',               # Mở popup (modal)
        'context': {'default_request_id': self.id},
        # Truyền ID phiếu vào popup
    }
```

### Xuất Excel:

```python
def action_export_excel(self):
    # Gắn với button "Xuất Excel"

    self.ensure_one()  # Chỉ 1 phiếu
    if self.state != 'approved':
        raise UserError('Chỉ xuất Excel khi đã phê duyệt.')

    wb = openpyxl.Workbook()  # Tạo file Excel
    ws = wb.active
    ws.title = 'Purchase Request'

    # Thêm header
    headers = ['STT', 'Sản phẩm', 'Số lượng', 'Đơn giá', 'Thành tiền']
    ws.append(headers)

    # Thêm dữ liệu từng dòng
    for idx, line in enumerate(self.request_line_ids, 1):
        qty = line.qty_approve if line.qty_approve != 0 else line.qty
        ws.append([
            idx,
            line.product_id.name,
            qty,
            line.price_unit,
            qty * line.price_unit,
        ])

    # Lưu vào bộ nhớ
    fp = io.BytesIO()
    wb.save(fp)
    fp.seek(0)

    # Tạo attachment (file đính kèm)
    attachment = self.env['ir.attachment'].create({
        'name': f'{self.name}.xlsx',
        'type': 'binary',
        'datas': base64.b64encode(fp.read()),
        'res_model': self._name,
        'res_id': self.id,
    })

    # Trả về URL download
    return {
        'type': 'ir.actions.act_url',
        'url': f'/web/content/{attachment.id}?download=true',
        'target': 'self',
    }
```

---

## PHẦN 3: MODEL DÒNG SẢN PHẨM

### File: `models/purchase_request_line.py`

```python
class PurchaseRequestLine(models.Model):
    _name = 'purchase.request.line'  # Model dòng chi tiết
    _order = 'id asc'                # Sắp xếp theo thứ tự tạo
```

### Các field:

```python
# Phiếu cha - liên kết về phiếu yêu cầu
request_id = fields.Many2one(
    comodel_name='purchase.request',
    required=True,
    ondelete='cascade'   # Xóa phiếu → xóa hết dòng
)

# Sản phẩm
product_id = fields.Many2one(
    comodel_name='product.product',
    required=True
)

# Đơn vị tính (cái, kg, mét...)
uom_id = fields.Many2one(
    comodel_name='uom.uom',
    required=True
)

# Số lượng yêu cầu
qty = fields.Float(default=1.0)

# Số lượng được duyệt (manager sửa khi chờ duyệt)
qty_approve = fields.Float(default=0.0)

# Đơn giá
price_unit = fields.Float(default=0.0)

# Thành tiền - tự tính
total = fields.Float(
    compute='_compute_total',
    store=True
)
```

### Tự động lấy giá khi chọn sản phẩm:

```python
@api.onchange('product_id')
def _onchange_product_id(self):
    # onchange = tự chạy khi user thay đổi product_id

    if self.product_id:
        # 1. Tự điền đơn vị tính
        self.uom_id = (
            self.product_id.uom_id
            or self.product_id.uom_po_id
            or False
        )

        # 2. Tìm giá từ vendor
        sellers = self.product_id.seller_ids
        # seller_ids = danh sách nhà cung cấp của sản phẩm

        valid = sellers.filtered(
            lambda s: (
                s.min_qty <= self.qty
                and (not s.date_start or s.date_start <= today)
                and (not s.date_end or s.date_end >= today)
            )
        )
        # Filter: số lượng đủ + còn trong thời hạn

        if valid:
            seller = valid.sorted('sequence')[0]  # Lấy vendor ưu tiên nhất
            self.price_unit = seller.price         # Lấy giá
```

### Kiểm soát quyền sửa (write):

```python
def write(self, vals):
    for rec in self:
        parent_state = rec.request_id.state  # Lấy trạng thái phiếu cha

        if parent_state == 'wait':
            # Đang chờ duyệt
            if not self.env.user.has_group('group_manager'):
                raise UserError('Chỉ quản lý mới được sửa.')

            # Manager chỉ được sửa qty_approve
            if any(f not in ('qty_approve',) for f in vals):
                raise UserError(
                    'Chỉ được sửa số lượng phê duyệt.'
                )

        elif parent_state not in ('draft',):
            # Đã duyệt / từ chối → không sửa được
            raise UserError('Không được sửa khi đã xử lý.')

    return super().write(vals)
```

---

## PHẦN 4: WIZARD TỪ CHỐI

### File: `models/purchase_request_reject_wizard.py`

```python
class PurchaseRequestRejectWizard(models.TransientModel):
    # TransientModel = model tạm, tự xóa sau khi dùng xong

    request_id = fields.Many2one(
        comodel_name='purchase.request',
        readonly=True,  # Hiển thị thôi, không sửa
        default=lambda self: self.env['purchase.request'].browse(
            self.env.context.get('default_request_id')
        )
        # Lấy ID phiếu từ context (được truyền từ action_reject)
    )

    reason = fields.Text(required=True)  # Lý do từ chối

    def action_confirm_reject(self):
        # Button "Xác nhận" trong popup

        self.ensure_one()

        if not self.reason or not self.reason.strip():
            raise UserError('Vui lòng nhập lý do.')

        # Gọi method của phiếu cha để từ chối
        self.request_id.action_do_reject(self.reason)

        # Đóng popup
        return {"type": "ir.actions.act_window_close"}
```

### Luồng từ chối:

```
Click "Từ chối" trên form
    │
    ▼
action_reject() trả về dict
    │
    ▼
Odoo mở WIZARD POPUP
    │
    ├── request_id = PR00001 (đã pre-fill từ context)
    └── reason = "" (trống, user nhập)
    │
    ▼
User nhập lý do → Click "Xác nhận"
    │
    ▼
action_confirm_reject()
    │
    ├── Validate: phải nhập lý do
    │
    ├── Gọi self.request_id.action_do_reject(reason)
    │     ├── state = 'cancel'
    │     ├── rejection_reason = reason
    │     ├── rejecter_id = user hiện tại
    │     └── date_reject = hôm nay
    │
    └── return act_window_close
            │
            ▼
        Popup đóng + Form refresh → thấy state = Từ chối
```

---

## PHẦN 5: BẢO MẬT - PHÂN QUYỀN

### File: `security/purchase_request_security.xml`

#### Tạo groups:

```xml
<!-- Nhóm Người dùng -->
<record id="group_user" model="res.groups">
    <field name="name">Người dùng</field>
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
    <!-- implied_ids = kế thừa quyền từ base.group_user -->
</record>

<!-- Nhóm Quản lý -->
<record id="group_manager" model="res.groups">
    <field name="name">Quản lý</field>
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
    <!-- Manager cũng kế thừa base.group_user -->
</record>
```

#### Record Rules (ir.rule):

```xml
<!-- User: chỉ thấy phiếu của mình -->
<record id="rule_purchase_request_user" model="ir.rule">
    <field name="model_id" ref="model_purchase_request"/>
    <field name="domain_force">[('request_id', '=', user.id)]</field>
    <!-- user.id = ID user đang login -->
    <field name="groups" eval="[(4, ref('group_user'))]"/>
</record>

<!-- Manager: thấy phiếu của mình + subordinate -->
<record id="rule_purchase_request_manager" model="ir.rule">
    <field name="domain_force">[
        '|',
        ('request_id', '=', user.id),
        ('request_id.employee_ids.parent_id.user_id', '=', user.id)
    ]</field>
    <!-- '|' = OR -->
    <!-- Dịch: (phiếu tôi) HOẶC (phiếu người tôi quản lý) -->
</record>
```

### ACL (ir.model.access.csv):

```csv
id,name,model,group,read,write,create,delete
access_purchase_request_user,...,group_user,1,1,1,1
access_purchase_request_manager,...,group_manager,1,1,1,1
```

---

## PHẦN 6: SEQUENCE - TỰ SINH SỐ PHIẾU

### File: `data/ir_sequence_pr.xml`

```xml
<record id="seq_purchase_request" model="ir.sequence">
    <field name="code">purchase_request_seq</field>
    <field name="prefix">PR</field>
    <field name="padding">5</field>
    <!-- padding=5 → PR00001, PR00002, PR00003... -->
</record>
```

→ Khi gọi `.next_by_code('purchase_request_seq')`:
- Lần 1: PR00001
- Lần 2: PR00002
- ...
- Lần 99: PR00099
- Lần 100: PR00100

---

## TÓM TẮT NHANH

### Mỗi model làm gì?

| Model | Ý nghĩa |
|---|---|
| `purchase_request` | Phiếu yêu cầu mua hàng |
| `purchase_request_line` | Dòng chi tiết sản phẩm |
| `purchase_request_reject_wizard` | Popup nhập lý do từ chối |

### Mối quan hệ:

```
purchase_request (1)─────(N) purchase_request_line (N)───(1) product.product
     │                                                    │
     │ Many2one                                          │ Many2one
     │                                                    │
     │                    uom.uom ◄───(N)┘
     │
     └───(N) res.users (request_id - người yêu cầu)
     │
     └───(N) res.users (approver_id - người duyệt)
     │
     └───(N) res.users (rejecter_id - người từ chối)
     │
     └───(N) hr.department
```

### Phân quyền:

| Hành động | User | Manager |
|---|---|---|
| Tạo phiếu | ✅ | ✅ |
| Sửa phiếu (draft) | ✅ | ✅ |
| Gửi duyệt | ✅ | ✅ |
| Quay lại draft | ✅ | ✅ |
| Phê duyệt | ❌ | ✅ |
| Từ chối | ❌ | ✅ |
| Xuất Excel | ✅ (approved) | ✅ (approved) |
| Xóa | ❌ | ❌ |

### Các decorator trong Odoo:

| Decorator | Ý nghĩa |
|---|---|
| `@api.model` | Method không cần record (class method) |
| `@api.multi` | Method chạy trên nhiều record (mặc định) |
| `@api.onchange('field')` | Chạy khi field thay đổi |
| `@api.depends('f1', 'f2')` | Tính lại khi f1, f2 thay đổi |
| `@api.constrains('f1', 'f2')` | Validate khi f1, f2 thay đổi |

---

## CÂU HỎI THƯỜNG GẶP

**Q: `TransientModel` khác `Model` chỗ nào?**
A: `TransientModel` tự xóa sau khi dùng xong. Dùng cho wizard/popup. `Model` lưu vĩnh viễn trong database.

**Q: `has_group()` kiểm tra gì?**
A: Kiểm tra user hiện tại có thuộc group đó không. VD: `has_group('purchase_request_custom.group_manager')` → True nếu là Manager.

**Q: `ensure_one()` để làm gì?**
A: Đảm bảo `self` chỉ chứa 1 record. Nếu có nhiều hơn → báo lỗi. Dùng khi logic chỉ áp dụng cho 1 phiếu.

**Q: Tại sao dùng `action_do_reject(reason)` thay vì ghi trực tiếp?**
A: Vì từ chối có thể gọi từ 2 nơi: (1) Wizard popup, (2) API. Tách riêng method `action_do_reject` để tái sử dụng.

**Q: `ir.rule` hoạt động ở tầng nào?**
A: Tầng DATABASE. Mỗi khi query (search, read...), Odoo tự thêm WHERE clause vào SQL. User KHÔNG THỂ truy vấn được record không thuộc domain của mình.
