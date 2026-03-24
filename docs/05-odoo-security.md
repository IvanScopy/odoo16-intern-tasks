# Phần 7: Security trong Odoo

## 1. Tổng quan

Odoo có 3 lớp bảo mật:
1. **Record Rules** - Ràng buộc bản ghi (ai được đọc/sửa/xóa bản ghi nào)
2. **Access Control Lists (ACL)** - Quyền trên model (ai được thực hiện CRUD nào)
3. **Field Access** - Quyền trên field (ai được thấy/sửa field nào)

---

## 2. Access Control List (ir.model.access.csv)

File `security/ir.model.access.csv` định nghĩa quyền CRUD trên từng model.

### Cấu trúc file CSV

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_crm_customer_request,crm.customer.request,
    model_crm_customer_request,
    base.group_user,1,1,1,1
```

| Cột | Ý nghĩa |
|---|---|
| `id` | XML ID của rule này |
| `name` | Tên mô tả (thường trùng model) |
| `model_id:id` | Tên model: `model_` + tên model (dấu `.` → `_`) |
| `group_id:id` | Nhóm: `base.group_user` = Tất cả nhân viên nội bộ |
| `perm_read` | 1=được đọc, 0=không |
| `perm_write` | 1=được sửa, 0=không |
| `perm_create` | 1=được tạo, 0=không |
| `perm_unlink` | 1=được xóa, 0=không |

### Ví dụ từ code của bạn:

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_crm_customer_request,crm.customer.request,
    model_crm_customer_request,
    base.group_user,1,1,1,1
access_crm_customer_request_wizard,crm.customer.request.import.wizard,
    model_crm_customer_request_import_wizard,
    base.group_user,1,1,1,1
```

- **Model `crm.customer.request`**: Nhân viên được full CRUD (1,1,1,1)
- **Model `crm.customer.request.import.wizard`**: Nhân viên được full CRUD
- TransientModel (wizard): thường chỉ cần perm_create=1 (tạo và xóa tự động)

### Quy tắc đặt tên model_id

| `_name` trong Python | `model_id:id` trong CSV |
|---|---|
| `crm.customer.request` | `model_crm_customer_request` |
| `crm.lead` | `model_crm_lead` |
| `product.product` | `model_product_product` |

---

## 3. Các nhóm quyền có sẵn (base module)

| Group | Ý nghĩa |
|---|---|
| `base.group_user` | Nhân viên nội bộ (đăng nhập được) |
| `base.group_public` | Khách (không đăng nhập) |
| `base.group_portal` | Portal user (khách hàng bên ngoài) |
| `base.group_system` | Quản trị hệ thống (toàn quyền) |

Với CRM module, thêm:
- `sales_team.group_sale_salesman` - Nhân viên kinh doanh
- `sales_team.group_sale_manager` - Quản lý kinh doanh

---

## 4. Record Rules (ir.rule)

Record rules giới hạn **bản ghi cụ thể** mà user được phép truy cập.

### Cách tạo qua Python (code):

```python
# Thêm vào model
class CustomerRequest(models.Model):
    _name = 'crm.customer.request'

    # Record rule thường khai báo trong data file XML
    # Hoặc trong _sql_constraints (cho SQL)
```

### Cách tạo qua XML (data file):

```xml
<record id="rule_crm_customer_request_user" model="ir.rule">
    <field name="name">Customer Request: user can only read their own</field>
    <field name="model_id" ref="model_crm_customer_request"/>
    <field name="domain_force">
        [('opportunity_id.user_id', '=', user.id)]
    </field>
    <field name="perm_read" eval="1"/>
    <field name="perm_write" eval="1"/>
    <field name="perm_create" eval="1"/>
    <field name="perm_unlink" eval="1"/>
</record>
```

- `domain_force`: domain Odoo → record nào match thì user được truy cập
- `groups`: có thể giới hạn rule cho nhóm cụ thể

---

## 5. Field Access (groups trên field)

```python
# Chỉ user thuộc group mới thấy/sửa field
sale_price = fields.Float(
    string='Giá bán',
    groups='base.group_user',
)

# Hoặc trong view XML
<field name="sale_price" groups="base.group_system"/>
```

---

## 6. Record Rules mặc định trong Odoo

Odoo tự động tạo record rules cho các model có `user_id` hoặc `partner_id`:

```python
# Trong crm.lead, Odoo có rule mặc định:
# - Nhân viên sale: chỉ thấy lead của mình và team mình
# - Manager: thấy tất cả
```

---

## 7. Security - Checklist khi tạo module mới

1. [ ] Tạo file `security/ir.model.access.csv`
2. [ ] Thêm quyền cho mỗi model mới
3. [ ] Khai báo trong `__manifest__.py` → `'data': ['security/ir.model.access.csv', ...]`
4. [ ] Thêm vào manifest **TRƯỚC** views
5. [ ] Nếu cần giới hạn record: tạo `ir.rule` XML
6. [ ] Nếu field nhạy cảm: thêm `groups` attribute

### Lỗi thường gặp:

```
Access Error: Access Denied
```
→ Thiếu quyền trong ir.model.access.csv, hoặc record rule chặn.

```
Access Error: Access rights are required for this operation
```
→ Dùng `sudo()` nhưng cần kiểm tra lại quyền.

---

## 8. Sudo() - Chạy với quyền admin

```python
# Trong controller (không có user đăng nhập)
lead = request.env['crm.lead'].sudo().create(lead_vals)
# .sudo() bỏ qua tất cả quyền

# Tạo wizard
wizard = self.env['crm.customer.request.import.wizard'].sudo().create(vals)
```

### Khi nào dùng sudo():
- **Controller** (HTTP endpoint): vì request không có user context
- **Import/Export**: batch operations không có user cụ thể
- **Automated actions**: chạy với quyền admin

### Khi nào KHÔNG dùng sudo():
- Trong business logic thông thường
- Khi cần kiểm tra quyền thực tế của user

---

## 9. Record Rules trong crm.lead (mặc định)

```python
# Odoo tự tạo rules cho crm.lead:
# 1. "Employee: own records only" - Nhân viên chỉ thấy lead gán cho mình
# 2. "Manager: all records of team" - Quản lý thấy tất cả lead của team
# 3. "Portal: own records only" - Portal chỉ thấy lead của mình

# Các field quan trọng ảnh hưởng đến rule:
# - user_id: người phụ trách → phân quyền theo user
# - team_id: team kinh doanh → phân quyền theo team
# - privacy_visibility: public / employees / followers
```

---

## 10. Security trong Controller (API)

```python
# controllers/controllers.py
class CrmLeadApi(http.Controller):
    @http.route('/api/crm/lead', type='json', auth='public', csrf=False, cors='*')
    def create_lead(self, **kwargs):
        # auth='public': cho phép gọi không cần đăng nhập
        # Tự xử lý validation thay vì dựa vào Odoo ACL

        # Dùng sudo() vì auth='public' không có user context
        lead = request.env['crm.lead'].sudo().create(lead_vals)
```

### Các auth modes:
| `auth` | Ý nghĩa |
|---|---|
| `user` | Yêu cầu đăng nhập (mặc định) |
| `public` | Cho phép anonymous (cần cẩn thận bảo mật) |
| `none` | Không context (dùng trong init) |

---

## 11. Multi-Company Security

Nếu dùng multi-company:
- Mỗi model cần có `company_id` field
- Record rule: `('company_id', 'in', [False, user.company_id.id])`
- ACL: thêm vào ir.model.access.csv cho từng company

---

## 12. Tóm tắt nhanh ACL vs Record Rules

| | ACL (ir.model.access.csv) | Record Rules (ir.rule) |
|---|---|---|
| Phạm vi | Toàn bộ model | Bản ghi cụ thể |
| Cấp độ | CRUD operations | Read, Write, Create, Unlink |
| Ai? | Nhóm user | Domain filter |
| Khi nào check | Trước | Sau khi ACL pass |
