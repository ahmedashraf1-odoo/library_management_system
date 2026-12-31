from odoo import api, fields, models, tools, _
from odoo.exceptions import AccessError, UserError


class Fine(models.Model):
    _name = 'library.fine'
    _description = 'Library Fine'
    _order = 'id desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    name = fields.Char(string='Fine', readonly=True, copy=False, default='New')
    borrowing_id = fields.Many2one(
        'library.borrowing', string='Borrowing', required=True,
        readonly=True, ondelete='restrict', copy=False)
    member_id = fields.Many2one(
        'library.member', string='Member',
        related='borrowing_id.member_id', store=True)
    days_late = fields.Integer(string='Days Late', readonly=True)
    books_count = fields.Integer(string='Books', readonly=True)
    rate = fields.Float(string='Rate', readonly=True, help='Fine per book per day, copied from Settings on creation')
    amount = fields.Float(string='Amount', compute='_compute_amount', store=True)
    state = fields.Selection(
        [('unpaid', 'Unpaid'), ('paid', 'Paid'), ('waived', 'Waived')],
        default='unpaid', required=True, readonly=True, copy=False,tracking=1)
    date_paid = fields.Date(string='Date Paid', readonly=True, copy=False)
    note = fields.Text(string='Reason')

    _sql_constraints = [
        ('borrowing_unique', 'unique(borrowing_id)', 'A borrowing can have only one fine.'),
    ]

    @api.depends('days_late', 'books_count', 'rate')
    def _compute_amount(self):
        for fine in self:
            fine.amount = fine.days_late * fine.books_count * fine.rate

    @api.model_create_multi
    def create(self, vals):
        # sudo: librarians cannot read system parameters
        rate = float(self.env['ir.config_parameter'].sudo().get_param('library.fine_per_day', 10))
        for rec in vals:
            if rec.get('state') == 'waived':
                self._check_waive_rights()
            # always taken from Settings, then frozen on the record
            rec['rate'] = rate
            if rec.get('name', 'New') == 'New':
                rec['name'] = self.env['ir.sequence'].next_by_code('library.fine') or 'New'
        return super().create(vals)

    def write(self, vals):
        # hiding the button is not enough: block a direct RPC write too
        if vals.get('state') == 'waived':
            self._check_waive_rights()
        return super().write(vals)

    def _check_waive_rights(self):
        if not self.env.su and not self.env.user.has_group('library_management_system.manager_library_group'):
            raise AccessError(_('Only a library manager can waive a fine.'))

    def _check_unpaid(self):
        if any(fine.state != 'unpaid' for fine in self):
            raise UserError(_('Only unpaid fines can be paid or waived.'))

    def action_pay(self):
        self._check_unpaid()
        self.write({'state': 'paid', 'date_paid': fields.Date.context_today(self)})
        return True

    def action_waive(self):
        """Open the wizard that asks for the reason."""
        self.ensure_one()
        self._check_waive_rights()
        self._check_unpaid()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Waive Fine'),
            'res_model': 'library.fine.waive.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_fine_id': self.id, 'default_reason': self.note},
        }