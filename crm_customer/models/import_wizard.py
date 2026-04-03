import base64
import io
from datetime import datetime

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.fields import Command


class CustomerRequestImportWizard(models.TransientModel):
    _name = 'crm.customer.request.import.wizard'
    _description = 'Import Customer Requests from Excel'

    import_file = fields.Binary(
        string='Excel File',
        required=True,
        help='.xlsx file. Columns: Product Code, Quantity, Date (YYYY-MM-DD), Description'
    )
    import_filename = fields.Char(string='Filename')

    def _parse_excel(self, file_content):
        try:
            import openpyxl
        except ImportError:
            raise UserError(_('openpyxl is not installed'))

        wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(file_content)))
        ws = wb.active
        headers = [cell.value for cell in ws[1]]
        records = []
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not any(cell for cell in row):
                continue

            record = dict(zip(headers, row))
            records.append({
                'product_code': record.get('Mã sản phẩm'),
                'qty': record.get('Số lượng', 1),
                'date_str': record.get('Ngày'),
                'description': record.get('Mô tả', ''),
                'row': row_idx,
            })

        return records

    def action_import(self):
        self.ensure_one()

        if not self.import_file:
            raise UserError(_('Please select an Excel file'))

        active_id = self.env.context.get('active_id')
        active_model = self.env.context.get('active_model')

        if active_model != 'crm.lead' or not active_id:
            raise UserError(_('Can only import from Opportunity form'))

        opportunity = self.env['crm.lead'].browse(active_id)
        if opportunity.type == 'opportunity' and opportunity.probability != 0:
            raise UserError(_('Cannot import after leaving New stage'))

        rows = self._parse_excel(self.import_file)

        requests_to_create = []
        errors = []

        for row_data in rows:
            product = None
            if row_data['product_code']:
                product = self.env['product.template'].search(
                    [('default_code', '=', str(row_data['product_code']))], limit=1)

            if not product:
                errors.append(
                    _("Row %s: Product not found '%s'") % (
                        row_data['row'], row_data['product_code'])
                )
                continue

            request_date = fields.Date.today()
            if row_data['date_str']:
                if isinstance(row_data['date_str'], str):
                    for fmt in ('%Y-%m-%d', '%d/%m/%Y'):
                        try:
                            request_date = datetime.strptime(
                                row_data['date_str'], fmt
                            ).date()
                            break
                        except ValueError:
                            continue
                    else:
                        errors.append(
                            _("Row %s: Invalid date '%s'") % (
                                row_data['row'], row_data['date_str'])
                        )
                        continue
                elif isinstance(row_data['date_str'], datetime):
                    request_date = row_data['date_str'].date()

            requests_to_create.append({
                'opportunity_id': opportunity.id,
                'product_id': product.id if product else False,
                'qty': row_data['qty'] or 1.0,
                'date': request_date,
                'name': row_data['description'] or '',
            })

        if errors:
            raise UserError('\n'.join(errors))

        if requests_to_create:
            self.env['crm.customer.request'].create(requests_to_create)

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Import Successful'),
                'message': _('%s request(s) created.') % len(requests_to_create),
                'sticky': False,
            }
        }
