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
        'data/website_menu_data.xml',
        'views/base_menu.xml',
        'views/book.xml',
        'views/book_category.xml',
        'views/borrowing.xml',
        'views/borrowing_line.xml',
        'views/fine.xml',
        'views/member.xml'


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