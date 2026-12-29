"""Shared helpers for the Library REST API (/api/library/v1)."""
import functools
import hmac
import json
 
import psycopg2
from werkzeug.exceptions import NotFound
 
from odoo import http
from odoo.exceptions import MissingError, UserError, ValidationError
from odoo.http import request
 
API_PREFIX = '/api/library/v1'
DEFAULT_LIMIT = 20
MAX_LIMIT = 100
 
 
def sudo_model(name):
    # sudo: the routes are public (no logged-in user). This is only reached
    # after check_api_key() passed, so the API acts as a service account.
    return request.env[name].sudo()
 
 
def json_response(data, status=200):
    return request.make_json_response(data, status=status)
 
 
def error_response(code, message):
    return json_response({'error': {'code': code, 'message': message}}, status=code)
 
 
def check_api_key():
    """True only if the X-API-Key header matches library.api_key."""
    # sudo: reading a system parameter on a public route
    expected = request.env['ir.config_parameter'].sudo().get_param('library.api_key')
    given = request.httprequest.headers.get('X-API-Key', '')
    return bool(expected) and hmac.compare_digest(given.encode(), expected.encode())
 
 
def _integrity_message(error):
    """Turn a PostgreSQL error into the message written on the model."""
    for model in request.env.registry.values():
        for key, _definition, message in model._sql_constraints:
            if error.diag.constraint_name == f'{model._table}_{key}':
                return message
    if error.diag.column_name:
        return f'Missing required field: {error.diag.column_name}'
    return 'Invalid or duplicated data'
 
 
def api_endpoint(func):
    """401 without a valid key, and one JSON shape for every error."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if not check_api_key():
            return error_response(401, 'Invalid or missing API key')
        try:
            # We return a response instead of raising, so Odoo would commit:
            # the savepoint undoes half-done writes.
            with request.env.cr.savepoint():
                return func(*args, **kwargs)
        except (NotFound, MissingError):
            return error_response(404, 'Record not found')
        except (UserError, ValidationError) as e:
            return error_response(400, str(e.args[0]))
        except psycopg2.IntegrityError as e:
            return error_response(400, _integrity_message(e))
        except (ValueError, TypeError):
            return error_response(400, 'Invalid input')
    return wrapper
 
 
def api_route(path, method):
    """http.route + API key check, written once for all endpoints."""
    def decorator(func):
        route = http.route(f'{API_PREFIX}{path}', type='http', auth='public',
                           csrf=False, methods=[method])
        return route(api_endpoint(func))
    return decorator
 
 
def get_record(model, record_id):
    record = sudo_model(model).browse(record_id).exists()
    if not record:
        raise NotFound()
    return record
 
 
def get_body(allowed):
    """The JSON body, keeping only the allowed keys."""
    body = json.loads(request.httprequest.get_data(as_text=True) or '{}')
    if not isinstance(body, dict):
        raise ValidationError('Body must be a JSON object')
    return {key: value for key, value in body.items() if key in allowed}
 
 
def paginate(params):
    limit = int(params.get('limit') or DEFAULT_LIMIT)
    offset = int(params.get('offset') or 0)
    return min(max(limit, 1), MAX_LIMIT), max(offset, 0)
 
 
def list_response(model, domain, serialize, params):
    limit, offset = paginate(params)
    records = sudo_model(model)
    return json_response({
        'data': [serialize(r) for r in records.search(domain, limit=limit, offset=offset)],
        'total': records.search_count(domain),
        'limit': limit,
        'offset': offset,
    })
 