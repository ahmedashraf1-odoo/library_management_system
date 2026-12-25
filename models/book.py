from odoo import fields, models

class Book(models.Model):
    _name = 'library.book'
    _description = 'Book'
    
    name = fields.Char(string='Title')
    category_id = fields.Many2one('library.book.category', string='Category')


