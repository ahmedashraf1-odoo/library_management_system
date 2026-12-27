from odoo import fields, models, api
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'


    library_loan_days = fields.Integer(string='Loan Days', default=14, config_parameter='library.loan_days')
    library_max_books = fields.Integer(string='Max Books', default=3, config_parameter='library.max_books')
    library_fine_per_day = fields.Float(string='Fine per Day', default=10, config_parameter='library.fine_per_day')

    @api.constrains('library_loan_days', 'library_max_books', 'library_fine_per_day')
    def _check_library_values(self):
        for settings in self:
            if (settings.library_loan_days <= 0 or settings.library_max_books <= 0
                    or settings.library_fine_per_day <= 0):
                raise ValidationError('Value must be greater than zero.')