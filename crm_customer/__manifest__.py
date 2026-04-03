# -*- coding: utf-8 -*-
{
    'name': "CRM Customer Request Management",
    'summary': "Manage customer requests linked to CRM opportunities",
    'description': """
        CRM Customer Request Management module.
        - Customer request board linked to CRM opportunities
        - Auto-compute quantity and revenue totals
        - Create quotations from customer requests
        - Import requests from Excel file
        - REST API to create leads
    """,
    'author': "Tung",
    'category': 'Sales',
    'version': '0.1',
    'depends': ['base', 'crm', 'sale_management'],
    'application': True,
    'data': [
        'security/ir.model.access.csv',
        'views/crm_customer_request_views.xml',
        'views/import_wizard_view.xml',
        'views/crm_lead_inherit_views.xml',
        'views/menus.xml',
    ],
    'external_dependencies': {
        'python': ['openpyxl'],
    },
}
