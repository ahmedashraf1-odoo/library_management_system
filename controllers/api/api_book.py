from odoo import http

from .api_common import (api_route, get_body, get_record, json_response,
                         list_response, sudo_model)

MODEL = 'library.book'
FIELDS = ('name', 'isbn', 'author', 'category_id', 'total_copies', 'publish_year')


def serialize_book(book):
    return {
        'id': book.id,
        'name': book.name,
        'isbn': book.isbn,
        'author': book.author,
        'category': {'id': book.category_id.id, 'name': book.category_id.name},
        'publish_year': book.publish_year or None,
        'total_copies': book.total_copies,
        'copies_available': book.copies_available,
        'is_published': book.is_published,
    }


class LibraryBookAPI(http.Controller):

    @api_route('/books', 'GET')
    def list_books(self, **params):
        domain = []
        q = params.get('q')
        if q:
            domain += ['|', '|', ('name', 'ilike', q), ('author', 'ilike', q),
                       ('isbn', 'ilike', q)]
        if params.get('category_id'):
            domain.append(('category_id', '=', int(params['category_id'])))
        if params.get('available') == '1':
            domain.append(('copies_available', '>', 0))
        if params.get('published') in ('0', '1'):
            domain.append(('is_published', '=', params['published'] == '1'))
        return list_response(MODEL, domain, serialize_book, params)

    @api_route('/books/<int:book_id>', 'GET')
    def get_book(self, book_id):
        return json_response({'data': serialize_book(get_record(MODEL, book_id))})

    @api_route('/books', 'POST')
    def create_book(self, **params):
        book = sudo_model(MODEL).create(get_body(FIELDS))
        return json_response({'data': serialize_book(book)}, 201)

    @api_route('/books/<int:book_id>', 'PUT')
    def update_book(self, book_id):
        book = get_record(MODEL, book_id)
        book.write(get_body(FIELDS + ('is_published',)))
        return json_response({'data': serialize_book(book)})

    @api_route('/books/<int:book_id>', 'DELETE')
    def delete_book(self, book_id):
        book = get_record(MODEL, book_id)
        book.write({'active': False})  # archive, never delete
        return json_response({'data': {'id': book.id, 'active': False}})