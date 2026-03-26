from odoo import models, fields, api
from odoo.exceptions import UserError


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

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            # Auto-fill UoM from product's default UoM
            self.uom_id = self.product_id.uom_id or self.product_id.uom_po_id or False
            # Auto-fill price from vendor pricelist
            today = fields.Date.today()
            qty = self.qty or 1.0
            seller = False
            if self.product_id.seller_ids:
                # Filter by min_qty and date validity, order by sequence ASC
                valid_sellers = self.product_id.seller_ids.filtered(
                    lambda s: s.min_qty <= qty
                    and (not s.date_start or s.date_start <= today)
                    and (not s.date_end or s.date_end >= today)
                )
                if valid_sellers:
                    # Sort by sequence (lowest = highest priority) and take first
                    seller = valid_sellers.sorted('sequence', reverse=False)[:1]
            if seller:
                self.price_unit = seller.price
            else:
                self.price_unit = 0.0
        else:
            self.uom_id = False
            self.price_unit = 0.0

    @api.model
    def create(self, vals):
        parent = self.env['purchase.request'].browse(vals.get('request_id'))
        if parent and parent.state != 'draft':
            raise UserError('Chi co the them dong chi tiet khi o trang thai du thao.')
        return super().create(vals)

    def unlink(self):
        for rec in self:
            if rec.request_id.state != 'draft':
                raise UserError('Chi co the xoa dong chi tiet khi o trang thai du thao.')
        return super().unlink()

    def write(self, vals):
        for rec in self:
            parent_state = rec.request_id.state
            if parent_state == 'wait':
                if not self.env.user.has_group('purchase_request_custom.group_manager'):
                    raise UserError('Chi thanh vien khong the sua dong chi tiet khi dang cho phe duyet.')
                if any(f not in ('qty_approve',) for f in vals):
                    raise UserError('Chi duoc sua so luong phe duyet trong trang thai cho phe duyet.')
            elif parent_state not in ('draft',):
                raise UserError('Chi duoc sua dong chi tiet khi o trang thai du thao.')
        return super().write(vals)
