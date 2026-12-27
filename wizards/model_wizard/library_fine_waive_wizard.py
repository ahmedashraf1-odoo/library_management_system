from odoo import _, api, fields, models
from odoo.exceptions import UserError


class LibraryFineWaiveWizard(models.TransientModel):
    _name = 'library.fine.waive.wizard'
    _description = 'Waive Fine'

    fine_id = fields.Many2one('library.fine', string='Fine', readonly=True)
    # required in the view; checked in the method so an empty reason raises UserError
    reason = fields.Text(string='Reason')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get('active_model') == 'library.fine':
            res.setdefault('fine_id', self.env.context.get('active_id'))
        return res

    def action_confirm_waive(self):
        self.ensure_one()
        reason = (self.reason or '').strip()
        if not reason:
            raise UserError(_('A reason is required to waive a fine.'))
        self.fine_id._check_waive_rights()
        self.fine_id._check_unpaid()
        self.fine_id.write({'state': 'waived', 'note': reason})
        return {'type': 'ir.actions.act_window_close'}