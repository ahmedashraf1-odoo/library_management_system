from odoo import http

from .api_common import (api_route, get_body, get_record, json_response,
                         list_response, sudo_model)

MODEL = 'library.member'
FIELDS = ('name', 'email', 'phone', 'end_membership')


def serialize_member(member):
    return {
        'id': member.id,
        'member_no': member.member_no,
        'name': member.name,
        'email': member.email or None,
        'phone': member.phone or None,
        'state': member.state,
        'end_membership': member.end_membership or None,
        'borrowed_count': member.borrowed_count,
        'books_max': member.books_max,
        'unpaid_fine_total': member.unpaid_fine_total,
    }


class LibraryMemberAPI(http.Controller):

    @api_route('/members', 'GET')
    def list_members(self, **params):
        domain = []
        if params.get('q'):
            domain.append(('name', 'ilike', params['q']))
        if params.get('state'):
            domain.append(('state', '=', params['state']))
        return list_response(MODEL, domain, serialize_member, params)

    @api_route('/members/<int:member_id>', 'GET')
    def get_member(self, member_id):
        return json_response({'data': serialize_member(get_record(MODEL, member_id))})

    @api_route('/members', 'POST')
    def create_member(self, **params):
        member = sudo_model(MODEL).create(get_body(FIELDS))
        return json_response({'data': serialize_member(member)}, 201)

    @api_route('/members/<int:member_id>', 'PUT')
    def update_member(self, member_id):
        member = get_record(MODEL, member_id)
        member.write(get_body(FIELDS))
        return json_response({'data': serialize_member(member)})

    @api_route('/members/<int:member_id>/suspend', 'POST')
    def suspend_member(self, member_id):
        member = get_record(MODEL, member_id)
        member.action_suspend()
        return json_response({'data': serialize_member(member)})

    @api_route('/members/<int:member_id>/activate', 'POST')
    def activate_member(self, member_id):
        member = get_record(MODEL, member_id)
        member.action_activate()
        return json_response({'data': serialize_member(member)})