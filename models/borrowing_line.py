from odoo import fields, models
from odoo.exceptions import UserError
class BorrowingLine(models.Model):
    _name = 'library.borrowing.line'
    _description = 'Borrowing Line'