from odoo import models, fields, api

class CustomerRequest(models.Model):
    _name = 'crm.customer.request'
    _description = 'Nhu cầu khách hàng'
    _order = 'date desc, id desc'

    name = fields.Char(string='Mô tả', help='Mô tả ngắn gọn về nhu cầu của khách hàng')
    product_id = fields.Many2one(
        comodel_name='product.product',
        string = 'Sản phẩm',
        required=True,
        ondelete='restrict',
        index=True
    )
    opportunity_id = fields.Many2one(
        comodel_name='crm.lead',
        string = 'cơ hội',
        required=True,
        ondelete='cascade',
        index=True,
        domain=[('type','=','opportunity')]
    )
    date = fields.Date(
        string='Ngày',
        required=True,
        default=lambda self: fields.Date.today(),
        index = True
    )
    qty = fields.Float(
        string='Số lượng',
        digits='Product Unit of Measure',
        default=1.0,
        help='Số lượng sản phẩm yêu cầu'
    )
    unit_price = fields.Float(
        string='Đơn giá',
        digits='Product Price',
        compute='_compute_unit_price',
        store=True,
        help='Giá bán từ sản phẩm'
    )
    total_value = fields.Float(
        string='Giá trị',
        digits='Product Price',
        compute='_compute_total_value',
        store=True,
        help='Giá trị = số lượng * đơn giá'
    )

    @api.depends('product_id')
    def _compute_unit_price(self):
        for record in self:
            if record.product_id:
                record.unit_price = record.product_id.lst_price
            else:
                record.unit_price = 0.0
    
    @api.depends('qty', 'unit_price')
    def _compute_total_value(self):
        for record in self:
                record.total_value = record.qty * record.unit_price
