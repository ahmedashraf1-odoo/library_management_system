from odoo import http
from odoo.exceptions import UserError

from .api_common import (api_route, get_body, get_record, json_response,
                         list_response, sudo_model)

MODEL = 'library.book.category'


def serialize_category(category):
    return {'id': category.id, 'name': category.name, 'book_count': category.book_count}


class LibraryCategoryAPI(http.Controller):

    @api_route('/categories', 'GET')
    def list_categories(self, **params):
        domain = [('name', 'ilike', params['q'])] if params.get('q') else []
        return list_response(MODEL, domain, serialize_category, params)

    @api_route('/categories', 'POST')
    def create_category(self, **params):
        category = sudo_model(MODEL).create(get_body(('name',)))
        return json_response({'data': serialize_category(category)}, 201)

    @api_route('/categories/<int:category_id>', 'PUT')
    def update_category(self, category_id):
        category = get_record(MODEL, category_id)
        category.write(get_body(('name',)))
        return json_response({'data': serialize_category(category)})

    @api_route('/categories/<int:category_id>', 'DELETE')
    def delete_category(self, category_id):
        category = get_record(MODEL, category_id)
        # archived books still point to the category
        books = sudo_model('library.book').with_context(active_test=False)
        if books.search_count([('category_id', '=', category.id)]):
            raise UserError('Cannot delete a category that still has books.')
        category.unlink()
        return json_response({'data': {'id': category_id, 'deleted': True}})