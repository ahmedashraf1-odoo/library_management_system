from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class Member(models.Model):
    _name = 'library.member'
    _description = 'Library Member'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # === Core Fields ===
    name = fields.Char(string='Name', required=True,tracking=1)
    member_no = fields.Char(string='Member No.', readonly=True, copy=False)
    email = fields.Char(string='Email',required=True,tracking=1)
    phone = fields.Char(string='Phone',required=True)
    date_join = fields.Date(string='Join Date', default=fields.Date.context_today,readonly=True,tracking=1)
    end_membership = fields.Date(string='Membership Ends',default=lambda self: fields.Date.context_today(self) + relativedelta(years=1))
    books_max = fields.Integer(string='Max Books', readonly=True,
                               default=lambda self: self._default_books_max())
    active = fields.Boolean(default=True)
    state = fields.Selection(
        [('active', 'Active'),
         ('suspended', 'Suspended')],
        string='Status', default='active', required=True)

    # === Relationship ===
    partner_id = fields.Many2one('res.partner', string='Contact')
    borrowing_ids = fields.One2many('library.borrowing', 'member_id', string='Borrowings')

    # === Computed Fields ===
    borrowed_count = fields.Integer(string='Borrowed Books',
                                    compute='_compute_borrowed_count', store=True)
    unpaid_fine_total = fields.Float(string='Unpaid Fines',
                                     compute='_compute_unpaid_fine_total')

    _sql_constraints = [
        ('member_no_unique', 'UNIQUE(member_no)', 'Member number must be unique.'),
    ]

    # === DEFAULTS ===
    def _default_books_max(self):
        # sudo: librarians have no read access on ir.config_parameter
        return int(self.env['ir.config_parameter'].sudo().get_param('library.max_books', 3))

    # === COMPUTE ===
    @api.depends('borrowing_ids.state', 'borrowing_ids.line_ids')
    def _compute_borrowed_count(self):
        """Count the books (not the borrowings) the member has now"""
        for record in self:
            current = record.borrowing_ids.filtered(
                lambda b: b.state in ('borrowed', 'overdue'))
            record.borrowed_count = len(current.line_ids)

    # def _compute_unpaid_fine_total(self):
    #     # Temporary: finish this after the fine model is ready
    #     for record in self:
    #         record.unpaid_fine_total = 0.0
#
    @api.depends('borrowing_ids.fine_ids.state', 'borrowing_ids.fine_ids.amount')
    def _compute_unpaid_fine_total(self):
        for record in self:
            unpaid = record.borrowing_ids.fine_ids.filtered(lambda f: f.state == 'unpaid')
            record.unpaid_fine_total = sum(unpaid.mapped('amount'))

    # === CRUD ===
    @api.model_create_multi
    def create(self, vals_list):
        """Set the member number and create the contact if it is missing"""
        for vals in vals_list:
            if not vals.get('member_no'):
                vals['member_no'] = self.env['ir.sequence'].next_by_code('library.member')
            if not vals.get('partner_id'):
                # sudo: librarians may not have the right to create contacts
                partner = self.env['res.partner'].sudo().create({
                    'name': vals.get('name'),
                    'email': vals.get('email'),
                    'phone': vals.get('phone'),
                })
                vals['partner_id'] = partner.id
        return super().create(vals_list)

    # === VALIDATION ===
    @api.constrains('books_max')
    def _check_books_max(self):
        for record in self:
            if record.books_max < 1:
                raise ValidationError("Max books must be at least 1.")

    @api.constrains('date_join', 'end_membership')
    def _check_end_membership(self):
        for record in self:
            if record.date_join and record.end_membership and record.end_membership < record.date_join:
                raise ValidationError("End date must be after join date.")

    # === ACTIONS ===
    def action_suspend(self):
        self.write({'state': 'suspended'})

    def action_activate(self):
        self.write({'state': 'active'})

    def action_grant_portal_access(self):
        self.ensure_one()
        if not self.email:
            raise UserError("Add an email before granting portal access.")
        wizard = self.env['portal.wizard'].with_context(
            active_ids=self.partner_id.ids).create({})
        return wizard._action_open_modal()

    # === SMART BUTTONS ===
    def action_view_borrowings(self):
        self.ensure_one()
        return {
            'name': 'Borrowings',
            'type': 'ir.actions.act_window',
            'res_model': 'library.borrowing',
            'view_mode': 'tree,form',
            'domain': [('member_id', '=', self.id)],
            'context': {'default_member_id': self.id},
        }