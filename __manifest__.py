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
        'views/base_menu.xml',
        'views/book_view.xml',
        'views/book_category_view.xml',
        'views/borrowing_view.xml',
        'views/borrowing_line_view.xml',
        'views/fine_view.xml',
        'views/member_view.xml'


    ],
    'assets': {
        'web.assets_backend': [''
                               ]
    },
    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    },
    'application': True,
}