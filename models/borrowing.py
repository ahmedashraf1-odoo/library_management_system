from odoo import api, fields, models, tools, _

class Borrowing(models.Model):
    _name = 'library.borrowing'
    _description = 'Library Borrowing'