from odoo import fields, models, _
from odoo.exceptions import UserError


class PurchaseRequestRejectWizard(models.TransientModel):
    _name = 'purchase.request.reject.wizard'
    _description = 'Purchase Request Rejection Wizard'

    request_id = fields.Many2one(
        comodel_name='purchase.request',
        string='Request',
        readonly=True,
        default=lambda self: self.env['purchase.request'].browse(
            self.env.context.get('default_request_id')
        ),
    )
    reason = fields.Text(
        string='Rejection Reason',
        required=True,
    )

    def action_confirm_reject(self):
        self.ensure_one()
        if not self.reason or not self.reason.strip():
            raise UserError(_('Please enter a rejection reason.'))
        self.request_id.action_do_reject(self.reason)
        return {'type': 'ir.actions.act_window_close'}
