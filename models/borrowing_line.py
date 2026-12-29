from odoo import fields, models
from odoo.exceptions import UserError
class BorrowingLine(models.Model):
    _name = 'library.borrowing.line'
    _description = 'Borrowing Line'

    borrowing_id = fields.Many2one(
        'library.borrowing', required=True, ondelete='cascade')
    book_id = fields.Many2one(
        'library.book', required=True, ondelete='restrict')

    state = fields.Selection(related='borrowing_id.state', store=True)
    member_id = fields.Many2one(related='borrowing_id.member_id', store=True)
    borrow_date = fields.Date(related='borrowing_id.borrow_date',store=True)
    due_date = fields.Date(related='borrowing_id.due_date',store=True)
    # borrow_date = fields.Date(default=fields.Date.context_today, required=True) 

    # CHECK-BOOK: match names and types with library.book, then uncomment
    author = fields.Char(related='book_id.author')
    category_id = fields.Many2one(related='book_id.category_id')
    isbn = fields.Char(related='book_id.isbn')


    _sql_constraints = [
        ('unique_borrowing_book',
         'unique(borrowing_id, book_id)',
         'Book already added to this borrowing.'),
    ]