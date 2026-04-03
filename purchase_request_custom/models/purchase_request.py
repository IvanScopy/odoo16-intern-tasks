import base64
import io

import openpyxl
import openpyxl.styles

from odoo import _, models, fields, api
from odoo.exceptions import UserError


class PurchaseRequest(models.Model):
    _name = 'purchase.request'
    _description = 'Purchase Request'
    _order = 'date desc, id desc'

    name = fields.Char(
        string='Request Number',
        readonly=True,
        copy=False,
        default=lambda self: _('New Request'),
    )
    department_id = fields.Many2one(
        comodel_name='hr.department',
        string='Department',
        required=True,
        default=lambda self: self.env.user.employee_ids[:1].department_id or False,
        ondelete='restrict',
        index=True,
    )
    request_id = fields.Many2one(
        comodel_name='res.users',
        string='Requester',
        required=True,
        default=lambda self: self.env.user,
        ondelete='restrict',
        index=True,
    )
    approver_id = fields.Many2one(
        comodel_name='res.users',
        string='Approver',
        ondelete='restrict',
        index=True,
    )
    date = fields.Date(
        string='Request Date',
        required=True,
        default=lambda self: fields.Date.today(),
        index=True,
    )
    date_approve = fields.Date(
        string='Approval Date',
        copy=False,
    )
    rejection_reason = fields.Text(
        string='Rejection Reason',
        copy=False,
    )
    rejecter_id = fields.Many2one(
        comodel_name='res.users',
        string='Rejected By',
        copy=False,
        index=True,
    )
    date_reject = fields.Date(
        string='Rejection Date',
        copy=False,
    )
    description = fields.Text(
        string='Description',
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('wait', 'Waiting Approval'),
            ('approved', 'Approved'),
            ('cancel', 'Rejected'),
        ],
        string='Status',
        default='draft',
        copy=False,
        index=True,
    )
    request_line_ids = fields.One2many(
        comodel_name='purchase.request.line',
        inverse_name='request_id',
        string='Request Lines',
    )
    total_qty = fields.Float(
        string='Total Quantity',
        compute='_compute_totals',
        store=True,
        digits='Product Unit of Measure',
    )
    total_amount = fields.Float(
        string='Total Amount',
        compute='_compute_totals',
        store=True,
        digits='Product Price',
    )

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New' or not vals.get('name'):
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
                raise UserError(_('You cannot delete a request that is not in Draft state.'))
        return super().unlink()

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('You can only submit a request from Draft state.'))
            if not rec.request_line_ids:
                raise UserError(_('Please add at least one line before submitting the request.'))
            rec.state = 'wait'

    def action_return_to_draft(self):
        for rec in self:
            if rec.state != 'wait':
                raise UserError(_('You can only return to Draft from Waiting Approval state.'))
            rec.state = 'draft'

    def action_approve(self):
        for rec in self:
            if not self.env.user.has_group('purchase_request_custom.group_manager'):
                raise UserError(_('Only managers can approve requests.'))
            if rec.state != 'wait':
                raise UserError(_('You can only approve a request from Waiting Approval state.'))
            rec.state = 'approved'
            rec.date_approve = fields.Date.today()

    def action_reject(self):
        for rec in self:
            if not self.env.user.has_group('purchase_request_custom.group_manager'):
                raise UserError(_('Only managers can reject requests.'))
            if rec.state != 'wait':
                raise UserError(_('You can only reject a request from Waiting Approval state.'))
        return {
            'name': _('Reject Request'),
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
            raise UserError(_('You can only export to Excel when the request is approved.'))

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Purchase Request'
        headers = [
            _('No.'),
            _('Product'),
            _('Quantity'),
            _('Unit of Measure'),
            _('Unit Price'),
            _('Total'),
        ]
        ws.append(headers)
        for col_idx, _col in enumerate(headers, start=1):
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
        filename = '%s_%s.xlsx' % (self.name, date_str)
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(fp.read()),
            'res_model': self._name,
            'res_id': self.id,
        })
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/%d?download=true' % attachment.id,
            'target': 'self',
        }
