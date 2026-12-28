{
    'name': "Libarary Management",
    'author': "NTI TEAM",
    'version': '17.0.1.0.0',
    'license': 'LGPL-3',
    'category': "services",
    'depends': ['base','mail','website','portal'],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'security/portal_rules.xml',
        'views/base_menu.xml',
        'views/setting_view.xml',
        'data/website_menu_data.xml',
        'data/sequence_borrowing.xml',
        'data/sequence_fine.xml',
        'data/settings_data.xml',
        'data/cron.xml',
        'wizards/views/library_fine_waive_wizard_view.xml',
        'views/book_category_view.xml',
        'views/book_view.xml',
        'views/borrowing_view.xml',
        'views/borrowing_line_view.xml',
        'views/fine_view.xml',
        'views/member_view.xml',
        'views/website_templates.xml',
        'views/book_details.xml',
        'views/portal_views.xml',
        'views/homepage.xml',

    ],
    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    },
    'application': True,
}