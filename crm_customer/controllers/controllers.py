from datetime import datetime

from odoo import fields
from odoo import http
from odoo.http import request

class CrmLeadApi(http.Controller):
    @http.route('/api/crm/lead', type='json', auth='public', methods=['POST'], csrf=False, cors='*')
    def create_lead(self, **kwargs):
        json_data= http.request.jsonrequest
        
        errors= []
        if not json_data.get('partner_name'):
            errors.append('partner_name bat buoc')
        if not json_data.get('email_from'):
            errors.append('email_from la bat buoc')

        if errors:
            return{
                'success': False,
                'message': 'Validation error',
                'errors': errors
            }
        
        try:
            lead_vals= {
                'name': json_data.get('partner_name', 'lead tu APi'),
                'type': 'lead',
                'partner_name': json_data.get('partner_name'),
                'contact_name': json_data.get('contact_name', ''),
                'email_from': json_data.get('email_from'),
                'phone': json_data.get('phone', ''),
                'description': json_data.get('description', ''),
            }

            if json_data.get('date_deadline'):
                try:
                    deadline = datetime.strptime(
                        json_data['date_deadline'], '%Y-%m-%d'
                    ).date()
                    lead_vals['date_deadline']=deadline
                except ValueError:
                    return {
                        'success': False,
                        'message': f"Sai định dạng date_deadline: '{json_data['date_deadline']}'. Dùng YYYY-MM-DD."
                    }
            
            lead = request.env['crm.lead'].sudo().create(lead_vals)

            requests_to_create = []
            for req in json_data.get('requests', []):
                product_code = req.get('product_code')
                if not product_code:
                    continue

                product = request.env['product.product'].sudo().search([
                    ('default_code', '=', str(product_code))
                ], limit=1)

                req_date = fields.Date.today()
                if req.get('date'):
                    try:
                        req_date = datetime.strptime(
                            req['date'], '%Y-%m-%d'
                        ).date()
                    except ValueError:
                        pass

                requests_to_create.append({
                    'opportunity_id': lead.id,
                    'product_id': product.id if product else False,
                    'qty': req.get('qty', 1.0),
                    'date': req_date,
                    'name': req.get('description', ''),
                })

            if requests_to_create:
                request.env['crm.customer.request'].sudo().create(requests_to_create)

            return {
                'success': True,
                'lead_id': lead.id,
                'lead_name': lead.name,
                'message': "lead dc tao"
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'er: {str(e)}'
            }