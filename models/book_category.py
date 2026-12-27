from odoo import api, fields, models


class BookCategory(models.Model):
    _name = 'library.book.category'
    _description = 'Book Category'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Category Name', required=True)
    book_ids = fields.One2many('library.book', 'category_id', string='Books')
    book_count = fields.Integer(string='Books Count', compute='_compute_book_count')
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True, tracking=True)
    image = fields.Image(string='Image', max_width=1024, max_height=1024)
    total_copies = fields.Integer(string='Total Copies', compute='_compute_copies')
    copies_available = fields.Integer(string='Copies Available', compute='_compute_copies')

    _sql_constraints = [
        ('unique_category_name', 'UNIQUE(name)', 'Category Name Must Be Unique.'),
    ]

    @api.depends('book_ids')
    def _compute_book_count(self):
        for record in self:
            record.book_count = len(record.book_ids)

    @api.depends('book_ids.total_copies', 'book_ids.copies_available')
    def _compute_copies(self):
        for category in self:
            category.total_copies = sum(category.book_ids.mapped('total_copies'))
            category.copies_available = sum(category.book_ids.mapped('copies_available'))


    #**** Smart Button Action

    def action_view_books(self):
        self.ensure_one()

        return {
            'type':'ir.actions.act_window',
            'name':'Books',
            'res_model':'library.book',
            'view_mode': 'tree,form',
            'domain':[('category_id', '=', self.id)],
            'context':{'default_category_id':self.id}
        }