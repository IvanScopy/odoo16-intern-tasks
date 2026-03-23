from odoo import models, fields, api
from odoo.exceptions import ValidationError
from odoo.fields import Command
# tại sao lại import những thư viện này ?


class CrmLeadExtend(models.Model):
    _name = 'crm.lead'
    _inherit = 'crm.lead'

    request_ids = fields.One2many(
        comodel_name = 'crm.customer.request',
        inverse_name='opportunity_id',
        string='Nhu cầu của KH'
    )
    total_request_qty = fields.Float(
        string = 'Tong so luong',
        digits = 'Product Unit of Measure',
        compute = '_compute_total_request_qty',
        store=True,
        help='Tong so luong san pham trong cac nhu cau'
    )
    request_total_value = fields.Float(
        string='Doanh so',
        digits='Product Price',
        compute='_compute_request_total_value',
        store=True,
        help='tong qty * don gia'
    )
    @api.depends('request_ids.qty')
    def _compute_total_request_qty(self):
        for record in self:
            record.total_request_total_qty = sum (req.qty for req in record.request_ids)
    
    @api.depends('request_ids.total_value')
    def _compute_request_total_value(self):
        for record in self: 
            record.request_total_value = sum( req.total_value for req in record.request_ids)
# cần giải thích các computed method
    def write(self, vals):
        if 'request_ids' in vals:#request_ids la cai gi tai sao co ai tao sao lai dung dau '' tuong tu voi probability o duoi
            for record in self:
                if record.type == 'opportunity' and record.probability !=0:
                    raise ValidationError('Không thể sửa nhu cầu')
        return super().write(vals)
    def action_new_quotation(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "sale_crm.sale_action_quotation_new"
        )

        quotation_context = self._prepare_opportunity_quotation_context()
        order_lines = []
        for req in self.request_ids:
            if req.product_id:
                order_lines.append(Command.create({
                    'product_id': req.product_id.id,
                    'product_uom_qty': req.qty,
                }))
        quotation_context['default_order_line']= order_lines
        quotation_context['search_default_opportunity_id']= self.id

        action['context'] = quotation_context #context là gì nó đang làm gì ở đây ????
        return action
    
    
    def action_import_requests(self):
        self.ensure_one()
        return{
            'name': 'Import nhu cau tu Excel',
            'type': 'ir.actions.act_window',
            'res_model': 'crm.customer.request.import.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_opportunity_id': self.id}
        }
