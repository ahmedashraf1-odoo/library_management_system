
from odoo import http
from odoo.http import request


class LibraryWebsite(http.Controller):

    @http.route('/', type='http', auth='public', website=True)
    def homepage(self, **kwargs):

        Book = request.env['library.book'].sudo()
        Category = request.env['library.book.category'].sudo()

        domain = [
            ('is_published', '=', True),
            ('active', '=', True),
        ]

        featured_books = Book.search(
            domain,
            limit=4,
            order='create_date desc'
        )

        categories = Category.search([
            ('active', '=', True),
        ], limit=6, order='name asc')

        total_books = Book.search_count(domain)

        return request.render(
            'library_management_system.library_homepage',
            {
                'featured_books': featured_books,
                'categories': categories,
                'total_books': total_books,
            }
        )

    @http.route(
    ['/library', '/library/page/<int:page>'],
    type='http',
    auth='public',
    website=True
    )
    def library_books(self, page=1, **kwargs):

        search_term = (kwargs.get('q') or '').strip()
        category_id = kwargs.get('cat')

        domain = [
            ('is_published', '=', True),
            ('active', '=', True),
        ]

        if search_term:
            domain += [
                '|', '|',
                ('name', 'ilike', search_term),
                ('author', 'ilike', search_term),
                ('isbn', 'ilike', search_term),
            ]

        selected_category_id = False

        if category_id:
            try:
                category_id = int(category_id)
                category = request.env[
                    'library.book.category'
                ].sudo().browse(category_id)

                if category.exists() and category.active:
                    selected_category_id = category.id
                    domain.append(('category_id', '=', category.id))

            except (ValueError, TypeError):
                pass

        Book = request.env['library.book'].sudo()

        total = Book.search_count(domain)

        pager = request.website.pager(
            url='/library',
            total=total,
            page=int(page),
            step=12,
            url_args={
                'q': search_term,
                'cat': selected_category_id or '',
            },
        )

        books = Book.search(
            domain,
            limit=12,
            offset=pager['offset'],
            order='name asc',
        )

        categories = request.env[
            'library.book.category'
        ].sudo().search([
            ('active', '=', True),
        ], order='name asc')

        return request.render(
            'library_management_system.website_library_books',
            {
                'books': books,
                'categories': categories,
                'search_term': search_term,
                'selected_category_id': selected_category_id,
                'pager': pager,
                'total_books': total,
            }
        )

    @http.route(
        '/library/book/<int:book_id>',
        type='http',
        auth='public',
        website=True
    )
    def book_details(self, book_id, **kwargs):

        book = request.env['library.book'].sudo().search([
            ('id', '=', book_id),
            ('is_published', '=', True),
            ('active', '=', True),
        ], limit=1)

        if not book:
            return request.not_found()

        return request.render(
            'library_management_system.website_book_details',
            {'book': book}
        )
