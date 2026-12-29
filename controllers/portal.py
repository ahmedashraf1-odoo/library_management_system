
from odoo import http
from odoo.http import request


class LibraryPortal(http.Controller):

    def _get_current_member(self):
        """Get the library member linked to the current portal user."""

        partner = request.env.user.partner_id

        return request.env['library.member'].sudo().search([
            ('partner_id', '=', partner.id),
        ], limit=1)

    @http.route(
        '/my/library',
        type='http',
        auth='user',
        website=True
    )
    def portal_library_dashboard(self, **kwargs):

        member = self._get_current_member()

        if not member:
            return request.render(
                'library_management_system.portal_library_dashboard',
                {
                    'member': False,
                    'borrowings': False,
                    'unpaid_fines_total': 0,
                    'unpaid_fines_count': 0,
                }
            )

        Borrowing = request.env['library.borrowing'].sudo()
        Fine = request.env['library.fine'].sudo()

        borrowings = Borrowing.search([
            ('member_id', '=', member.id),
            ('state', 'not in', ['draft', 'cancelled']),
        ], order='borrow_date desc', limit=5)

        unpaid_fines = Fine.search([
            ('member_id', '=', member.id),
            ('state', '=', 'unpaid'),
        ])

        return request.render(
            'library_management_system.portal_library_dashboard',
            {
                'member': member,
                'borrowings': borrowings,
                'unpaid_fines_total': sum(unpaid_fines.mapped('amount')),
                'unpaid_fines_count': len(unpaid_fines),
            }
        )

    @http.route(
        '/my/library/borrowings',
        type='http',
        auth='user',
        website=True
    )
    def portal_library_borrowings(self, **kwargs):

        member = self._get_current_member()

        if not member:
            return request.render(
                'library_management_system.portal_library_borrowings',
                {
                    'member': False,
                    'borrowings': [],
                }
            )

        borrowings = request.env['library.borrowing'].sudo().search([
            ('member_id', '=', member.id),
            ('state', 'not in', ['draft', 'cancelled']),
        ], order='borrow_date desc')

        return request.render(
            'library_management_system.portal_library_borrowings',
            {
                'member': member,
                'borrowings': borrowings,
            }
        )

    @http.route(
        '/my/library/fines',
        type='http',
        auth='user',
        website=True
    )
    def portal_library_fines(self, **kwargs):

        member = self._get_current_member()

        if not member:
            return request.render(
                'library_management_system.portal_library_fines',
                {
                    'member': False,
                    'fines': [],
                    'unpaid_fines_total': 0,
                }
            )

        fines = request.env['library.fine'].sudo().search([
            ('member_id', '=', member.id),
        ], order='id desc')

        unpaid_fines_total = sum(
            fines.filtered(
                lambda fine: fine.state == 'unpaid'
            ).mapped('amount')
        )

        return request.render(
            'library_management_system.portal_library_fines',
            {
                'member': member,
                'fines': fines,
                'unpaid_fines_total': unpaid_fines_total,
            }
        )
