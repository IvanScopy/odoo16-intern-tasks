from odoo import models, fields, api


class CustomerRequest(models.Model):
    _name = 'crm.customer.request'
    _description = 'Customer Request'
    _order = 'date desc, id desc'

    name = fields.Char(string='Description', help='Brief description of customer request')
    product_id = fields.Many2one(
        comodel_name='product.template',
        string='Product',
        required=True,
        ondelete='restrict',
        index=True
    )
    opportunity_id = fields.Many2one(
        comodel_name='crm.lead',
        string='Opportunity',
        required=True,
        ondelete='cascade',
        index=True,
        domain=[('type', '=', 'opportunity')]
    )
    date = fields.Date(
        string='Date',
        required=True,
        default=lambda self: fields.Date.today(),
        index=True
    )
    qty = fields.Float(
        string='Quantity',
        digits='Product Unit of Measure',
        default=1.0,
        help='Requested product quantity'
    )
    unit_price = fields.Float(
        string='Unit Price',
        digits='Product Price',
        compute='_compute_unit_price',
        store=True,
        help='Selling price from product'
    )
    total_value = fields.Float(
        string='Total Value',
        digits='Product Price',
        compute='_compute_total_value',
        store=True,
        help='Total value = quantity x unit price'
    )

    @api.depends('product_id')
    def _compute_unit_price(self):
        for record in self:
            if record.product_id:
                record.unit_price = record.product_id.list_price or 0.0
            else:
                record.unit_price = 0.0

    @api.depends('qty', 'unit_price')
    def _compute_total_value(self):
        for record in self:
            record.total_value = record.qty * record.unit_price
