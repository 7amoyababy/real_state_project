# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm', 'mail', 'payment', 'website', 'portal', 'base_automation', 'account'],

    # always loaded
    'data': [
        'security/property_security_records_access.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/portal_templates.xml',
        'reports/reports.xml',
        'reports/property_report_template.xml',
        'reports/tenant_report_template.xml',
        'reports/lease_report_template.xml',
        'reports/invoice_report_add_customer.xml',
        'views/payment_portal_templates.xml',
        'views/maintenance_portal_templates.xml',
        'views/property_templates.xml',
        'views/tenant_templates.xml',
        'data/mail_template_data.xml',
        'data/lease_automation.xml',
        'views/property_views.xml',
        'views/tenant_views.xml',
        'views/crm_lead_property_type.xml',
        'views/lease_views.xml',
        'views/contact_tenant_check_views.xml',
        'views/contact_search_views.xml',
        'views/lease_payment_views.xml',
        'views/payment_method_view.xml',
        'views/maintenance_request_views.xml',
        'wizard/lease_report_wizard.xml',
        'wizard/maintenance_request_wizard_views.xml',
        'wizard/lease_payment_wizard_views.xml',
        'wizard/bulk_action_maintenance_wizard_views.xml',
        'wizard/bulk_change_lease_state_wizard_view.xml',
        'views/menu.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 
}

