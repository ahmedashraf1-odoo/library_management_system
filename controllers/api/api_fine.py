from odoo import http

from .api_common import (api_route, get_body, get_record, json_response,
                         list_response, sudo_model)

MODEL = 'library.fine'


def serialize_fine(fine):
    return {
        'id': fine.id,
        'name': fine.name,
        'borrowing_id': fine.borrowing_id.id,
        'member': {'id': fine.member_id.id, 'name': fine.member_id.name},
        'days_late': fine.days_late,
        'books_count': fine.books_count,
        'rate': fine.rate,
        'amount': fine.amount,
        'state': fine.state,
    }


class LibraryFineAPI(http.Controller):

    @api_route('/fines', 'GET')
    def list_fines(self, **params):
        domain = []
        if params.get('state'):
            domain.append(('state', '=', params['state']))
        if params.get('member_id'):
            domain.append(('member_id', '=', int(params['member_id'])))
        return list_response(MODEL, domain, serialize_fine, params)

    @api_route('/fines/<int:fine_id>', 'GET')
    def get_fine(self, fine_id):
        return json_response({'data': serialize_fine(get_record(MODEL, fine_id))})

    @api_route('/fines/<int:fine_id>/pay', 'POST')
    def pay_fine(self, fine_id):
        fine = get_record(MODEL, fine_id)
        fine.action_pay()
        return json_response({'data': serialize_fine(fine)})

    @api_route('/fines/<int:fine_id>/waive', 'POST')
    def waive_fine(self, fine_id):
        fine = get_record(MODEL, fine_id)
        wizard = sudo_model('library.fine.waive.wizard').create({
            'fine_id': fine.id,
            'reason': get_body(('reason',)).get('reason'),
        })
        wizard.action_confirm_waive()  # checks the reason and the state
        return json_response({'data': serialize_fine(fine)})

    @api_route('/settings', 'GET')
    def get_settings(self):
        config = sudo_model('ir.config_parameter')
        return json_response({'data': {
            'loan_days': int(config.get_param('library.loan_days', 14)),
            'max_books': int(config.get_param('library.max_books', 3)),
            'fine_per_day': float(config.get_param('library.fine_per_day', 10)),
        }})