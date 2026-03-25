from odoo import models, fields, api
from odoo.exceptions import UserError


class PurchaseRequest(models.Model):
    _name = 'purchase.request'
    _description = 'Yeu cau mua hang'
    _order = 'date desc, id desc'

    name = fields.Char(
        string='Ma yeu cau',
        readonly=True,
        copy=False,
        default='Moi',
    )
    department_id = fields.Many2one(
        comodel_name='hr.department',
        string='Phong ban',
        required=True,
        default=lambda self: self.env.user.employee_ids[:1].department_id or False,
        ondelete='restrict',
        index=True,
    )
    request_id = fields.Many2one(
        comodel_name='res.users',
        string='Nguoi yeu cau',
        required=True,
        default=lambda self: self.env.user,
        ondelete='restrict',
        index=True,
    )
    approver_id = fields.Many2one(
        comodel_name='res.users',
        string='Nguoi phe duyet',
        ondelete='restrict',
        index=True,
    )
    date = fields.Date(
        string='Ngay yeu cau',
        required=True,
        default=lambda self: fields.Date.today(),
        index=True,
    )
    date_approve = fields.Date(
        string='Ngay phe duyet',
        copy=False,
    )
    description = fields.Text(
        string='Mo ta',
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Du thao'),
            ('wait', 'Cho phe duyet'),
            ('approved', 'Da phe duyet'),
            ('cancel', 'Tu choi'),
        ],
        string='Trang thai',
        default='draft',
        copy=False,
        index=True,
    )
    request_line_ids = fields.One2many(
        comodel_name='purchase.request.line',
        inverse_name='request_id',
        string='Chi tiet yeu cau',
    )
    total_qty = fields.Float(
        string='Tong so luong',
        compute='_compute_totals',
        store=True,
        digits='Product Unit of Measure',
    )
    total_amount = fields.Float(
        string='Tong tien',
        compute='_compute_totals',
        store=True,
        digits='Product Price',
    )

    @api.model
    def create(self, vals):
        if vals.get('name', 'Moi') == 'Moi' or not vals.get('name'):
            vals['name'] = self.env['ir.sequence'].next_by_code('purchase_request_seq') or 'PR00001'
        return super().create(vals)

    @api.onchange('department_id')
    def _onchange_department_id(self):
        for rec in self:
            if rec.department_id and rec.department_id.manager_id:
                rec.approver_id = rec.department_id.manager_id.user_id
            else:
                rec.approver_id = False

    @api.depends('request_line_ids.qty', 'request_line_ids.total')
    def _compute_totals(self):
        for rec in self:
            rec.total_qty = sum(rec.request_line_ids.mapped('qty'))
            rec.total_amount = sum(rec.request_line_ids.mapped('total'))

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Ban khong duoc phep xoa o trang thai khac du thao.')
        return super().unlink()
