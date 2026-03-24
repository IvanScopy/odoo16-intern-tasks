# Phần 6: Views, Actions, Menus trong Odoo

## 1. Views - Tổng quan

View định nghĩa giao diện hiển thị. Các loại chính:

| Loại | Mục đích |
|---|---|
| `ir.ui.view` | Định nghĩa cấu trúc layout XML |
| `tree` | Danh sách (bảng) |
| `form` | Form nhập liệu chi tiết |
| `search` | Thanh tìm kiếm + filter |
| `kanban` | Card view (kanban board) |
| `calendar` | Lịch |
| `pivot` | Bảng pivot |
| `graph` | Biểu đồ |
| `gantt` | Biểu đồ Gantt |
| `qweb` | Báo cáo QWeb |

---

## 2. Tree View (List View)

```xml
<!-- views/crm_customer_request_views.xml - Tree readonly -->
<record id="view_crm_customer_request_tree_readonly" model="ir.ui.view">
    <field name="name">crm.customer.request.tree.readonly</field>
    <field name="model">crm.customer.request</field>
    <field name="arch" type="xml">
        <!-- create/edit/delete="false" = chỉ đọc -->
        <tree create="false" edit="false" delete="false">
            <field name="product_id" options="{'no_open': True}" />
            <field name="date" />
            <field name="qty" />
            <field name="unit_price" readonly="1" />
            <field name="total_value" readonly="1" />
        </tree>
    </field>
</record>
```

### Thuộc tính tree:
- `create="true/false"` - Cho phép tạo mới
- `edit="true/false"` - Cho phép sửa
- `delete="true/false"` - Cho phép xóa
- `editable="top/bottom"` - Inline edit ngay trên list

### Field options:
- `options="{'no_open': True}"` - Click vào field không mở form (dùng cho Many2one)

### Tree editable:
```xml
<tree editable="bottom">
    <field name="product_id" />
    <field name="qty" />
</tree>
```
Cho phép sửa trực tiếp trên list mà không cần mở form.

---

## 3. Form View

```xml
<!-- views/crm_customer_request_views.xml -->
<record id="view_crm_customer_request_form" model="ir.ui.view">
    <field name="name">crm.customer.request.form</field>
    <field name="model">crm.customer.request</field>
    <field name="arch" type="xml">
        <form string="Nhu cầu khách hàng">
            <sheet>
                <!-- group chia cột -->
                <group>
                    <group>
                        <field name="product_id" options="{'no_open': True}"/>
                        <field name="date"/>
                    </group>
                    <group>
                        <field name="qty"/>
                        <field name="name"/>
                    </group>
                </group>

                <!-- Computed fields: readonly + force_save -->
                <field name="unit_price" readonly="1" force_save="1"/>
                <field name="total_value" readonly="1" force_save="1"/>
            </sheet>
        </form>
    </field>
</record>
```

### Cấu trúc form:
- `<sheet>`: wrapper chuẩn của Odoo 16
- `<group>`: nhóm field (chia cột tự động)
- `<group col="4">`: 4 cột
- `<div class="oe_title">`: tiêu đề
- `<notebook>`: tab container
- `<page>`: tab page
- `<field name="xxx" widget="xxx">`: widget tùy chỉnh

### Widget thường:
```xml
<field name="import_file" widget="binary" filename="import_filename" />
<!-- binary: hiện nút upload file -->
<!-- filename: trường lưu tên file -->

<field name="description" widget="html" />
<field name="image" widget="image" />
<field name="state" widget="statusbar" />
<field name="active" widget="boolean_toggle" />
<field name="phone" widget="phone" />
<field name="email" widget="email" />
```

### Readonly vs force_save:
- `readonly="1"`: không cho sửa trên UI
- `force_save="1"`: VẪN lưu được (dùng cho computed field)
- Không có `force_save`: computed field bị tính lại trước khi lưu, giá trị cũ không lưu được

### Button trong form:
```xml
<sheet>
    <div class="oe_button_box" name="request_button_box">
        <button
            name="%(action_crm_customer_request_import_wizard)d"
            type="action"
            string="Import Excel"
            class="oe_highlight"
            icon="fa-upload"
            context="{'default_opportunity_id': active_id}"/>
    </div>
    <!-- ... fields ... -->
</sheet>
```
- `oe_button_box`: container cho buttons
- `oe_highlight`: nút màu xanh
- `icon`: Font Awesome icon (fa-upload, fa-trash, etc.)
- `%(action_id)d`: thay bằng action ID (tương đương `ref()`)
- `context`: truyền context cho action

---

## 4. Inherit View (Mở rộng view)

Dùng `<xpath>` hoặc `position` để chèn/sửa view gốc.

```xml
<!-- views/crm_lead_inherit_views.xml -->
<record id="view_crm_lead_form_inherit_requests" model="ir.ui.view">
    <field name="name">crm.lead.form.inherit.requests</field>
    <field name="model">crm.lead</field>
    <!-- inherit từ view crm gốc -->
    <field name="inherit_id" ref="crm.crm_lead_view_form"/>
    <field name="arch" type="xml">
        <!-- Chèn page tab mới vào notebook -->
        <xpath expr="//notebook" position="inside">
            <page name="customer_requests" string="Nhu cầu khách hàng">
                <!-- Nội dung tab -->
            </page>
        </xpath>

        <!-- Chèn field vào group có sẵn -->
        <xpath expr="//group[@name='opportunity_partner']" position="inside">
            <field name="total_request_qty" readonly="1" force_save="1" />
            <field name="request_total_value" readonly="1" force_save="1" />
        </xpath>
    </field>
</record>
```

### Các position:
| Position | Ý nghĩa |
|---|---|
| `inside` | Chèn vào bên trong |
| `replace` | Thay thế |
| `before` | Trước |
| `after` | Sau |
| `attributes` | Sửa thuộc tính |

---

## 5. One2many Embedded (Embedded Tree/Form)

```xml
<!-- Trong form của crm.lead -->
<field name="request_ids" mode="tree" context="{'default_opportunity_id': active_id}">
    <!-- Inline tree ngay trong form -->
    <tree create="true" delete="true" edit="true">
        <field name="product_id" options="{'no_open': True}" />
        <field name="date" />
        <field name="qty" />
        <field name="name" />
        <field name="unit_price" readonly="1" force_save="1" />
        <field name="total_value" readonly="1" force_save="1" />
    </tree>
    <!-- Inline form khi click vào dòng -->
    <form>
        <sheet>
            <group>
                <field name="product_id" options="{'no_open': True}"/>
                <field name="date"/>
                <field name="qty"/>
                <field name="name"/>
                <field name="unit_price" readonly="1" force_save="1"/>
                <field name="total_value" readonly="1" force_save="1"/>
            </group>
        </sheet>
    </form>
</field>
```
- `mode="tree"`: mặc định hiện dạng bảng
- `context`: truyền default_opportunity_id để khi tạo request mới, opportunity_id tự điền
- Inline tree/form: cho phép CRUD trực tiếp mà không cần mở form riêng

---

## 6. Search View

```xml
<record id="view_crm_customer_request_search" model="ir.ui.view">
    <field name="model">crm.customer.request</field>
    <field name="arch" type="xml">
        <search>
            <field name="product_id" />
            <field name="opportunity_id" />
            <!-- Filter -->
            <filter name="filter_today" string="Hôm nay"
                domain="[('date', '=', (context_today() - relativedelta(days=1)).strftime('%Y-%m-%d'))]"/>
            <!-- Group -->
            <group expand="0" string="Group By">
                <filter name="group_product" string="Sản phẩm"
                    context="{'group_by': 'product_id'}"/>
                <filter name="group_date" string="Ngày"
                    context="{'group_by': 'date:month'}"/>
            </group>
        </search>
    </field>
</record>
```

---

## 7. Actions (ir.actions)

Action định nghĩa "điều gì xảy ra khi click menu/button".

### 7.1. Window Action (act_window)

```xml
<!-- views/crm_customer_request_views.xml -->
<record id="action_crm_customer_request_readonly" model="ir.actions.act_window">
    <field name="name">Quản lý nhu cầu</field>
    <field name="res_model">crm.customer.request</field>
    <field name="view_mode">tree,form</field>
    <!-- Chỉ định view cụ thể (override view mặc định) -->
    <field name="view_ids" eval="[
        (0, 0, {'view_mode': 'tree', 'view_id': ref('view_crm_customer_request_tree_readonly')}),
        (0, 0, {'view_mode': 'form', 'view_id': ref('view_crm_customer_request_form_readonly')})
    ]"/>
    <!-- Help hiển thị khi chưa có dữ liệu -->
    <field name="help" type="html">
        <p class="o_view_nocontent_smiling_face">
            Chưa có nhu cầu nào.
        </p>
    </field>
</record>
```

### 7.2. Wizard Action (act_window + target=new)

```xml
<!-- views/import_wizard_view.xml -->
<record id="action_crm_customer_request_import_wizard" model="ir.actions.act_window">
    <field name="name">Import nhu cầu từ Excel</field>
    <field name="res_model">crm.customer.request.import.wizard</field>
    <field name="view_mode">form</field>
    <field name="target">new</field>   <!-- popup modal -->
</record>
```

### 7.3. Action trả về từ Python method

```python
# models/crm_lead_inherit.py
def action_import_requests(self):
    return {
        'name': 'Import nhu cau tu Excel',
        'type': 'ir.actions.act_window',
        'res_model': 'crm.customer.request.import.wizard',
        'view_mode': 'form',
        'target': 'new',
        'context': {'default_opportunity_id': self.id}
    }
```

### 7.4. Client Action (act_client)

```python
# Trả về từ wizard sau khi import xong
return {
    'type': 'ir.actions.client',
    'tag': 'display_notification',
    'params': {
        'title': 'Import thành công',
        'message': f'Đã tạo {len(requests_to_create)} nhu cầu.',
        'sticky': False,
    }
}
```

| target | Ý nghĩa |
|---|---|
| `current` | Mở trong content area hiện tại (default) |
| `new` | Popup modal |
| `inline` | Inline editing |
| `fullscreen` | Toàn màn hình |

### 7.5. Other Action Types

- `ir.actions.act_url`: Redirect URL
- `ir.actions.act_server`: Server action (chạy Python code)
- `ir.actions.report`: Báo cáo (QWeb, PDF...)

---

## 8. Menus

```xml
<!-- views/menus.xml -->
<menuitem
    id="menu_crm_customer_request"
    name="Quan ly nhu cau"
    action="action_crm_customer_request_readonly"
    parent="crm.crm_menu_sales"
    sequence="2"/>
```

| Thuộc tính | Ý nghĩa |
|---|---|
| `id` | XML ID (duy nhất) |
| `name` | Tên hiển thị |
| `action` | Action được gọi khi click |
| `parent` | Menu cha (XML ID) |
| `sequence` | Thứ tự trong menu |
| `groups` | Giới hạn nhóm được thấy |
| `web_icon` | Icon hiển thị |

### Menu hierarchy:
```
Root Menu (parent="")
    └── Submenu (parent="module.menu_root")
        └── Menu Item (action="...")
```

### Cấu trúc menu CRM trong Odoo:
- `crm.crm_menu_root` - Menu CRM gốc
- `crm.crm_menu_sales` - Menu Sales
- `crm.menu_crm_config_lead` - Menu cấu hình

---

## 9. Luồng kết nối Menu → Action → View

```
Menu (crm_customer_request)
    └── Action (action_crm_customer_request_readonly)
            ├── res_model: crm.customer.request
            ├── view_mode: tree,form
            └── view_ids: [tree_view, form_view]
                    ├── Tree View (hiển thị danh sách)
                    └── Form View (chi tiết 1 record)
```

---

## 10. External ID / XML ID

- Dùng `ref('module.external_id')` hoặc `%(module.external_id)d` trong XML
- Dùng `self.env.ref('module.external_id')` trong Python
- Mặc định: module ghi `external_id` → không cần prefix
- Từ module khác: cần prefix `module.external_id`

---

## 11. Manifest - Đăng ký Views

```python
'data': [
    'security/ir.model.access.csv',
    'views/crm_customer_request_views.xml',
    'views/import_wizard_view.xml',
    'views/crm_lead_inherit_views.xml',
    'views/menus.xml',
],
```

Thứ tự trong manifest QUAN TRỌNG:
1. Security (csv) trước
2. Rồi đến views
3. Menu cuối cùng (vì menu phụ thuộc action)

Cập nhật module: `git pull && ./odoo-bin -u module_name -d db`
