{
    'name': "Purchase Request Custom",
    'summary': "Module quản lý yêu cầu mua hàng nội bộ",
    'description': "Quản lý yêu cầu mua hàng: tạo phiếu, phê duyệt, từ chối.",
    'author': "Intern",
    'category': 'Purchase',
    'version': '0.1',
    'depends': ['purchase', 'hr', 'product', 'base'],
    'application': True,
    'data': [
        'data/ir_sequence_pr.xml',
        'security/purchase_request_security.xml',
        'security/ir.model.access.csv',
        'views/purchase_request_menu_views.xml',
        'views/purchase_request_line_views.xml',
        'views/purchase_request_views.xml',
        'views/purchase_request_reject_wizard_views.xml',
    ],
}
