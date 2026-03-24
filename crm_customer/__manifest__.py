# -*- coding: utf-8 -*-
{
    'name': "Crm_customer Request Management",

    'summary': """
        Quản lý nhu cầu, chăm sóc KH và đơn hàng bán""",

    'description': """
        Module quản lý nhu cầu khách hàng trên CRM.
        -Bảng nhu cầu KH 
        -Bổ sung trường vào crm.lead
        -Tạo bảng giá từ Opportunity
        -Import nhu cầu từ Excell
        -Api tạo Lead
    """,

    'author': "Tùng",
    'website': "",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Sales',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm', 'sale_management'],
    'application': True,

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/crm_customer_request_views.xml',
        'views/import_wizard_view.xml',
        'views/crm_lead_inherit_views.xml',
        'views/menus.xml',
    ],

}