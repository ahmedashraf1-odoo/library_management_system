from odoo import Command, fields, http
from odoo.exceptions import ValidationError
from odoo.http import request

from .api_common import (api_route, get_body, get_record, json_response,
                         list_response, sudo_model)

MODEL = 'library.borrowing'


def serialize_borrowing(borrowing, with_lines=False):
    data = {
        'id': borrowing.id,
        'name': borrowing.name,
        'member': {'id': borrowing.member_id.id, 'name': borrowing.member_id.name},
        'state': borrowing.state,
        'borrow_date': borrowing.borrow_date or None,
        'due_date': borrowing.due_date or None,
        'return_date': borrowing.return_date or None,
        'days_late': borrowing.days_late,
        'books_count': borrowing.books_count,
    }
    if with_lines:
        data['lines'] = [{
            'book_id': line.book_id.id,
            'name': line.book_id.name,
            'author': line.book_id.author,
        } for line in borrowing.line_ids]
    return data


def borrowing_response(borrowing, status=200, **extra):
    data = serialize_borrowing(borrowing, with_lines=True)
    data.update(extra)
    return json_response({'data': data}, status)


class LibraryBorrowingAPI(http.Controller):

    @api_route('/borrowings', 'GET')
    def list_borrowings(self, **params):
        domain = []
        if params.get('state'):
            domain.append(('state', '=', params['state']))
        if params.get('member_id'):
            domain.append(('member_id', '=', int(params['member_id'])))
        if params.get('overdue') == '1':
            # includes late ones the daily cron has not marked yet
            domain += [('state', 'in', ['borrowed', 'overdue']),
                       ('due_date', '<', fields.Date.context_today(request.env.user))]
        return list_response(MODEL, domain, serialize_borrowing, params)

    @api_route('/borrowings/<int:borrowing_id>', 'GET')
    def get_borrowing(self, borrowing_id):
        return borrowing_response(get_record(MODEL, borrowing_id))

    @api_route('/borrowings', 'POST')
    def create_borrowing(self, **params):
        body = get_body(('member_id', 'book_ids', 'notes'))
        book_ids = body.get('book_ids')
        if not body.get('member_id') or not isinstance(book_ids, list) or not book_ids:
            raise ValidationError('member_id and book_ids[] are required.')
        member = sudo_model('library.member').browse(int(body['member_id'])).exists()
        if not member:
            raise ValidationError('Member not found.')
        books = sudo_model('library.book').browse([int(i) for i in book_ids]).exists()
        if len(books) != len(book_ids):
            raise ValidationError('One or more books were not found.')
        borrowing = sudo_model(MODEL).create({
            'member_id': member.id,
            'note': body.get('notes'),
            'user_id': False,  # no librarian: created through the API
            'line_ids': [Command.create({'book_id': book.id}) for book in books],
        })
        return borrowing_response(borrowing, 201)

    @api_route('/borrowings/<int:borrowing_id>/confirm', 'POST')
    def confirm_borrowing(self, borrowing_id):
        borrowing = get_record(MODEL, borrowing_id)
        borrowing.action_confirm()
        return borrowing_response(borrowing)

    @api_route('/borrowings/<int:borrowing_id>/return', 'POST')
    def return_borrowing(self, borrowing_id):
        borrowing = get_record(MODEL, borrowing_id)
        borrowing.action_return()
        fine = sudo_model('library.fine').search(
            [('borrowing_id', '=', borrowing.id)], limit=1)
        return borrowing_response(borrowing, fine={
            'id': fine.id, 'amount': fine.amount, 'state': fine.state,
        } if fine else None)

    @api_route('/borrowings/<int:borrowing_id>/cancel', 'POST')
    def cancel_borrowing(self, borrowing_id):
        borrowing = get_record(MODEL, borrowing_id)
        borrowing.action_cancel()
        return borrowing_response(borrowing)