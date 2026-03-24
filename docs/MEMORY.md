# Claude Opus Memory - Ivan Intern

## Current Project
- Working on Odoo 16 CRM module development
- Project path: /home/ivan/intern/odoo16-intern-tasks/crm_customer
- Module: CRM Customer Request Management
- Tech stack: Python, Odoo 16, XML views, openpyxl

## Module Overview
- **depends**: base, crm, sale_management
- **Models**: crm.lead (inherited), crm.customer.request, crm.customer.request.import.wizard
- **Controllers**: CrmLeadApi (REST API endpoint /api/crm/lead)
- **Security**: ir.model.access.csv for two models

## Key Patterns to Remember
- TransientModel for wizard
- Wizard inherits from models.TransientModel
- _inherit = 'crm.lead' for extending CRM
- One2many with inverse_name for parent-child relationship
- Computed fields with @api.depends and store=True
- Command.create() for adding O2M records
- action_import_requests opens wizard modal (target='new')
- base.group_user gives full CRUD to all internal users
- Import wizard pattern: _parse_excel + action_import
- display_notification for success feedback

## Study Guide (Odoo 16 Internship Review)

Chi tiết từng phần:
- [01-odoo-models.md](01-odoo-models.md) - Models, loại model, _inherit, _name
- [02-odoo-fields.md](02-odoo-fields.md) - Fields, Many2one, One2many, computed, default
- [03-odoo-default-methods.md](03-odoo-default-methods.md) - CRUD, browse/search, action methods, button types
- [04-odoo-views-actions-menus.md](04-odoo-views-actions-menus.md) - Tree/Form/Search views, Actions, Menus, Xpath, embedded O2M
- [05-odoo-security.md](05-odoo-security.md) - ACL, Record Rules, sudo(), groups
