import base64
import io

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
    rejection_reason = fields.Text(
        string='Ly do tu choi',
        copy=False,
    )
    rejecter_id = fields.Many2one(
        comodel_name='res.users',
        string='Nguoi tu choi',
        copy=False,
        index=True,
    )
    date_reject = fields.Date(
        string='Ngay tu choi',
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

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Chi co the gui yeu cau tu trang thai du thao.')
            rec.state = 'wait'

    def action_return_to_draft(self):
        for rec in self:
            if rec.state != 'wait':
                raise UserError('Chi co the tra ve du thao tu trang thai cho phe duyet.')
            rec.state = 'draft'

    def action_approve(self):
        for rec in self:
            if not self.env.user.has_group('purchase_request_custom.group_manager'):
                raise UserError('Chi quan ly moi co the phe duyet yeu cau.')
            if rec.state != 'wait':
                raise UserError('Chi co the phe duyet tu trang thai cho phe duyet.')
            rec.state = 'approved'
            rec.date_approve = fields.Date.today()

    def action_reject(self):
        for rec in self:
            if not self.env.user.has_group('purchase_request_custom.group_manager'):
                raise UserError('Chi quan ly moi co the tu choi yeu cau.')
            if rec.state != 'wait':
                raise UserError('Chi co the tu choi tu trang thai cho phe duyet.')
        return {
            'name': 'Tu choi yeu cau',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.request.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_request_id': self.id},
        }

    def action_do_reject(self, reason):
        for rec in self:
            rec.state = 'cancel'
            rec.rejection_reason = reason
            rec.rejecter_id = self.env.user
            rec.date_reject = fields.Date.today()

    def action_export_excel(self):
        self.ensure_one()
        if self.state != 'approved':
            raise UserError('Chi co the xuat Excel khi phieu da duoc phe duyet.')
        try:
            import openpyxl
        except ImportError:
            raise UserError('Thu vien openpyxl chua duoc cai dat. Vui long lien he quan tri.')
        import openpyxl.styles

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Chi tiet yeu cau'
        headers = ['STT', 'Ten San pham', 'So luong', 'Don vi tinh', 'Don gia', 'Thanh tien']
        ws.append(headers)
        for col_idx, _ in enumerate(headers, start=1):
            ws.cell(row=1, column=col_idx).font = openpyxl.styles.Font(bold=True)
        for row_idx, line in enumerate(self.request_line_ids, start=2):
            qty_export = line.qty_approve if line.qty_approve != 0 else line.qty
            ws.append([
                row_idx - 1,
                line.product_id.name or '',
                qty_export,
                line.uom_id.name or '',
                line.price_unit,
                qty_export * line.price_unit,
            ])
        for col in ws.columns:
            max_length = 0
            col_letter = col[0].column_letter
            for cell in col:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = min(max_length + 2, 40)
        fp = io.BytesIO()
        wb.save(fp)
        fp.seek(0)
        date_str = self.date_approve or fields.Date.today()
        filename = 'YCMH_%s_%s.xlsx' % (self.name, date_str)
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(fp.read()),
            'res_model': self._name,
            'res_id': self.id,
        })
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/binary/download_document?model=ir.attachment&id=%d&filename=%s' % (attachment.id, filename),
            'target': 'self',
        }
