from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.fields import Command


class CrmLeadExtend(models.Model):
    _name = 'crm.lead'
    _inherit = 'crm.lead'

    request_ids = fields.One2many(
        comodel_name='crm.customer.request',
        inverse_name='opportunity_id',
        string='Customer Requests'
    )
    total_request_qty = fields.Float(
        string='Total Quantity',
        digits='Product Unit of Measure',
        compute='_compute_total_request_qty',
        store=True,
        help='Total product quantity across all requests'
    )
    request_total_value = fields.Float(
        string='Total Revenue',
        digits='Product Price',
        compute='_compute_request_total_value',
        store=True,
        help='Total qty x unit price'
    )

    @api.depends('request_ids.qty')
    def _compute_total_request_qty(self):
        for record in self:
            record.total_request_qty = sum(req.qty for req in record.request_ids)

    @api.depends('request_ids.total_value')
    def _compute_request_total_value(self):
        for record in self:
            record.request_total_value = sum(req.total_value for req in record.request_ids)

    def write(self, vals):
        if 'request_ids' in vals:
            for record in self:
                if record.type == 'opportunity' and record.stage_id.id != 1:
                    for cmd in vals.get('request_ids', []):
                        if cmd[0] in (0, 1):
                            raise ValidationError(_('Cannot edit requests'))
        return super().write(vals)

    def action_new_quotation(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "sale_crm.sale_action_quotations_new"
        )

        quotation_context = self._prepare_opportunity_quotation_context()
        order_lines = []
        for req in self.request_ids:
            if req.product_id:
                order_lines.append(Command.create({
                    'product_id': req.product_id.id,
                    'product_uom_qty': req.qty,
                }))
        quotation_context['default_order_line'] = order_lines
        quotation_context['search_default_opportunity_id'] = self.id

        action['context'] = quotation_context
        return action

    def action_import_requests(self):
        self.ensure_one()
        return {
            'name': 'Import Requests from Excel',
            'type': 'ir.actions.act_window',
            'res_model': 'crm.customer.request.import.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_opportunity_id': self.id}
        }
