from odoo import models, fields, api


class PurchaseRequestLine(models.Model):
    _name = 'purchase.request.line'
    _description = 'Chi tiet yeu cau mua hang'
    _order = 'id asc'

    request_id = fields.Many2one(
        comodel_name='purchase.request',
        string='Yeu cau mua hang',
        required=True,
        ondelete='cascade',
        index=True,
    )
    product_id = fields.Many2one(
        comodel_name='product.product',
        string='San pham',
        required=True,
        ondelete='restrict',
        index=True,
    )
    uom_id = fields.Many2one(
        comodel_name='uom.uom',
        string='Don vi tinh',
        required=True,
        ondelete='restrict',
        index=True,
    )
    qty = fields.Float(
        string='So luong yeu cau',
        digits='Product Unit of Measure',
        default=1.0,
    )
    qty_approve = fields.Float(
        string='So luong phe duyet',
        digits='Product Unit of Measure',
        default=0.0,
    )
    price_unit = fields.Float(
        string='Don gia',
        digits='Product Price',
        default=0.0,
    )
    total = fields.Float(
        string='Thanh tien',
        compute='_compute_total',
        store=True,
        digits='Product Price',
    )

    @api.depends('qty', 'price_unit')
    def _compute_total(self):
        for rec in self:
            rec.total = rec.qty * rec.price_unit
