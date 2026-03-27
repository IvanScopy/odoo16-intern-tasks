from odoo import models, fields, api
from odoo.exceptions import UserError


class PurchaseRequestRejectWizard(models.TransientModel):
    _name = "purchase.request.reject.wizard"
    _description = "Wizard nhap ly do tu choi yeu cau mua hang"

    request_id = fields.Many2one(
        comodel_name="purchase.request",
        string="Yeu cau",
        readonly=True,
        default=lambda self: self.env["purchase.request"].browse(
            self.env.context.get("default_request_id")
        ),
    )
    reason = fields.Text(
        string="Ly do tu choi",
        required=True,
    )

    def action_confirm_reject(self):
        self.ensure_one()
        if not self.reason or not self.reason.strip():
            raise UserError("Vui long nhap ly do tu choi.")
        self.request_id.action_do_reject(self.reason)
        return {"type": "ir.actions.act_window_close"}
