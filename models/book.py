from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Book(models.Model):
    _name = "library.book"
    _description = "Library Book"
    _order = "name asc"
    _inherit = ['mail.thread', 'mail.activity.mixin']


    # === CORE FIELDS ===
    name = fields.Char(string="Book Title", required=True, index=True,tracking=1)
    isbn = fields.Char(string="ISBN", copy=False, required=True)
    author = fields.Char(string="Author", required=True)
    publish_year = fields.Integer(string="Publish Year")
    image = fields.Image(string="Cover", max_width=1024, max_height=1024)
    description = fields.Text(string="Description")
    is_published = fields.Boolean(string="Published", default=True)
    active = fields.Boolean(string="Active", default=True)
    category_id = fields.Many2one(
        "library.book.category",
        string="Category",
        required=True,
        ondelete="restrict",
        index=True,
    )
    # === COPIES ===
    total_copies = fields.Integer(string="Total Copies", default=1, required=True,tracking=1)
    borrowed_copies = fields.Integer(
        string="Borrowed Copies", compute="_compute_copies", store=True
    )
    copies_available = fields.Integer(
        string="Copies Available", compute="_compute_copies", store=True
    )

    # book_id on the line is owned by Sayed (ondelete="restrict" lives there)
    line_ids = fields.One2many(
        "library.borrowing.line", "book_id", string="Borrowing History"
    )
    # borrowing_ids = fields.Many2many(
    #     "library.borrowing",
    #     string="Borrowing History",
    #     compute="_compute_borrowing_ids",
    # )
    borrowing_count = fields.Integer(
        string="Borrowings", compute="_compute_borrowing_count"
    )

    _sql_constraints = [
        ("isbn_unique", "UNIQUE(isbn)", "ISBN must be unique."),
    ]

    # === COMPUTE ===
    @api.depends("line_ids.state", "total_copies")
    def _compute_copies(self):
        for record in self:
            borrowed_lines = record.line_ids.filtered(
                lambda l: l.state in ("borrowed", "overdue")
            )
            record.borrowed_copies = len(borrowed_lines)
            record.copies_available = record.total_copies - record.borrowed_copies

    @api.depends("line_ids.borrowing_id")
    def _compute_borrowing_ids(self):
        for record in self:
            record.borrowing_ids = record.line_ids.borrowing_id

    @api.depends("line_ids")
    def _compute_borrowing_count(self):
        for record in self:
            record.borrowing_count = len(record.line_ids)

    # === VALIDATION ===
    @api.constrains("total_copies")
    def _check_total_copies(self):
        for record in self:
            if record.total_copies < 1:
                raise ValidationError("Total copies must be at least 1.")
            if record.total_copies < record.borrowed_copies:
                raise ValidationError(
                    "Total copies cannot be less than borrowed copies."
                )

    # === SMART BUTTON ===
    def action_view_borrowings(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Borrowings",
            "res_model": "library.borrowing",
            "view_mode": "tree,form",
            "domain": [("line_ids.book_id", "=", self.id)],
        }
