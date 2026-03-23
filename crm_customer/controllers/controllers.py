# -*- coding: utf-8 -*-
# from odoo import http


# class CrmCustomer(http.Controller):
#     @http.route('/crm_customer/crm_customer', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/crm_customer/crm_customer/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('crm_customer.listing', {
#             'root': '/crm_customer/crm_customer',
#             'objects': http.request.env['crm_customer.crm_customer'].search([]),
#         })

#     @http.route('/crm_customer/crm_customer/objects/<model("crm_customer.crm_customer"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('crm_customer.object', {
#             'object': obj
#         })
