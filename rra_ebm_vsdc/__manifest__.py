# -*- coding: utf-8 -*-
{
    'name': 'RRA EBM/VSDC Integration',
    'version': '19.0.1.0.0',
    'category': 'Accounting/Localizations',
    'summary': 'Rwanda Revenue Authority Electronic Billing Machine Integration via VSDC',
    'description': """
        Commercial License-Protected RRA EBM/VSDC Integration for Odoo 19

        Features:
        - Multi-POS VSDC device support
        - License-based POS device limiting
        - Automatic invoice transmission to RRA
        - Offline retry queue system
        - RRA-compliant receipt printing
        - Full audit trail
        - Database-bound licensing

        Legal Notice:
        This module is NOT an EBM device. It integrates with RRA-approved VSDC devices.
        Users must possess valid VSDC devices and RRA authorization.
        No SaaS dependency - works entirely on-premises.
    """,
    'author': 'Commercial License Required',
    'website': 'https://example.com',
    'license': 'OPL-1',
    'depends': [
        'base',
        'account',
        'point_of_sale',
        'sale',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/cron_jobs.xml',
        'views/license_views.xml',
        'views/vsdc_device_views.xml',
        'views/pos_config_views.xml',
        'views/account_move_views.xml',
        'views/retry_queue_views.xml',
        'views/audit_log_views.xml',
        'views/menu_views.xml',
        'reports/pos_receipt_templates.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'rra_ebm_vsdc/static/src/js/pos_license_check.js',
            'rra_ebm_vsdc/static/src/js/pos_vsdc_integration.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'price': 999.00,
    'currency': 'USD',
    'images': ['static/description/banner.png'],
    'post_init_hook': 'post_init_hook',
}
