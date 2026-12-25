from odoo import api, fields, models, _,tools
from datetime import date, timedelta,datetime
from odoo.exceptions import UserError


class Borrowing(models.Model):
    _name = 'library.borrowing'
    _description = 'Library Borrowing'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'portal.mixin']

    name = fields.Char(default='New', readonly=True, copy=False)
    member_id = fields.Many2one(
        'library.member', string='Member', required=True,
        ondelete='restrict', tracking=True,
        domain=[('state', '=', 'active')])
    user_id = fields.Many2one(
        'res.users', string='Librarian',
        default=lambda self: self.env.user)
    borrow_date = fields.Date(default=fields.Date.context_today)
    due_date = fields.Date(
        compute='_compute_due_date', store=True, tracking=True)
    return_date = fields.Date(readonly=True, copy=False)
    line_ids = fields.One2many(
        'library.borrowing.line', 'borrowing_id', string='Books')
    books_count = fields.Integer(compute='_compute_books_count')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('borrowed', 'Borrowed'),
        ('overdue', 'Overdue'),
        ('returned', 'Returned'),
        ('cancelled', 'Cancelled'),
    ], default='draft', copy=False, tracking=True)
    days_late = fields.Integer(compute='_compute_days_late')
    note = fields.Text()

    # AFTER-MERGE (fine model): uncomment
    # fine_ids = fields.One2many('library.fine', 'borrowing_id', string='Fines')
    # fine_count = fields.Integer(compute='_compute_fine_count')

    # ---------- Compute ----------
    @api.depends('borrow_date')
    def _compute_due_date(self):
        # sudo: librarians have no read access on ir.config_parameter
        loan_days = int(self.env['ir.config_parameter'].sudo().get_param(
            'library.loan_days', 14))
        for rec in self:
            rec.due_date = (
                rec.borrow_date
                and rec.borrow_date + timedelta(days=loan_days))

    @api.depends('line_ids')
    def _compute_books_count(self):
        for rec in self:
            rec.books_count = len(rec.line_ids)

    @api.depends('due_date', 'return_date')
    def _compute_days_late(self):
        today = fields.Date.context_today(self)
        for rec in self:
            end = rec.return_date or today
            rec.days_late = (
                max(0, (end - rec.due_date).days) if rec.due_date else 0)

    # AFTER-MERGE (fine model): uncomment
    # @api.depends('fine_ids')
    # def _compute_fine_count(self):
    #     for rec in self:
    #         rec.fine_count = len(rec.fine_ids)

    def _compute_access_url(self):
        super()._compute_access_url()
        for rec in self:
            rec.access_url = '/my/borrowings/%s' % rec.id

    # ---------- CRUD ----------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'library.borrowing') or 'New'
        return super().create(vals_list)

    def unlink(self):
        if any(rec.state not in ('draft', 'cancelled') for rec in self):
            raise UserError(_(
                'Only draft or cancelled borrowings can be deleted.'))
        return super().unlink()

    # ---------- Workflow ----------
    def action_confirm(self):
        for rec in self:
            rec.confirm_action()

    def confirm_action(self):
        self.ensure_one()
        if self.state != 'draft':
            raise UserError(_('Only draft borrowings can be confirmed.'))
        member = self.member_id
        today = fields.Date.context_today(self)
        if member.state != 'active' or (
                member.end_membership and member.end_membership < today):
            raise UserError(_(
                'Member is suspended or membership has expired.'))
        if member.unpaid_fine_total > 0:
            raise UserError(_('Member has unpaid fines.'))
        if not self.line_ids:
            raise UserError(_('Add at least one book.'))
        if member.borrowed_count + len(self.line_ids) > member.books_max:
            raise UserError(_(
                'Member exceeds the allowed number of books.'))
        for line in self.line_ids:
            if line.book_id.copies_available < 1:
                raise UserError(_(
                    "Book '%s' has no available copies.",
                    line.book_id.display_name))
        self.state = 'borrowed'

    def action_return(self):
        for rec in self:
            if rec.state not in ('borrowed', 'overdue'):
                raise UserError(_(
                    'Only borrowed or overdue borrowings can be returned.'))
            rec.return_date = fields.Date.context_today(rec)
            rec.state = 'returned'
            if rec.days_late > 0:
                rec._create_fine()

    def _create_fine(self):
        self.ensure_one()
        self.env['library.fine'].create({
            'borrowing_id': self.id,
            'days_late': self.days_late,
            'books_count': self.books_count,
        })

    def action_cancel(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only draft borrowings can be cancelled.'))
            rec.state = 'cancelled'

    def action_reset_draft(self):
        for rec in self:
            if rec.state != 'cancelled':
                raise UserError(_(
                    'Only cancelled borrowings can be reset to draft.'))
            rec.state = 'draft'

    # ---------- Smart buttons ----------
    def action_view_books(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Books'),
            'res_model': 'library.book',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.line_ids.book_id.ids)],
        }

    # AFTER-MERGE (fine views): uncomment
    # def action_view_fines(self):
    #     self.ensure_one()
    #     action = self.env['ir.actions.actions']._for_xml_id(
    #         'management_library.action_library_fine')
    #     action['domain'] = [('borrowing_id', '=', self.id)]
    #     return action

    # ---------- Cron ----------
    @api.model
    def _cron_mark_overdue(self):
        today = fields.Date.context_today(self)
        late = self.search([
            ('state', '=', 'borrowed'),
            ('due_date', '<', today),
        ])
        for rec in late:
            rec.state = 'overdue'
            rec.message_post(body=_('This borrowing is now overdue.'))