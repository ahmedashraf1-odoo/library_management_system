from odoo import fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    library_loan_days = fields.Integer(string='Loan Days', config_parameter='library.loan_days', default=14)
    library_max_books = fields.Integer(string='Max Books', config_parameter='library.max_books', default=3)
    library_fine_per_day = fields.Float(string='Fine / Book / Day', config_parameter='library.fine_per_day', default=5)