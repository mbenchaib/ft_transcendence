from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


# 409: the request is valid but clashes with the current data (duplicate, record still in use...)
class Conflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'This change conflicts with existing data.'
    default_code = 'conflict'


def _first_message(data):
    # first readable message of a drf error body: {"detail": ...}, {"field": [...]} or [...]
    if isinstance(data, dict):
        if 'detail' in data:
            return str(data['detail'])
        if data:
            field, value = next(iter(data.items()))
            message = _first_message(value)
            return message if field == 'non_field_errors' else f'{field}: {message}'
    if isinstance(data, list) and data:
        return _first_message(data[0])
    return str(data)


def api_exception_handler(exc, context):
    # same body as drf, plus "error" with one message, like the auth views ({"error": "..."})
    response = exception_handler(exc, context)
    if response is not None:
        data = response.data if isinstance(response.data, dict) else {'errors': response.data}
        response.data = {'error': _first_message(response.data), **data}
    return response
