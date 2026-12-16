from django.db.models import ProtectedError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class Conflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'This change conflicts with existing data.'
    default_code = 'conflict'


def first_message(data):
    if isinstance(data, dict):
        if 'detail' in data:
            return str(data['detail'])
        if data:
            field, value = next(iter(data.items()))
            message = first_message(value)
            return message if field == 'non_field_errors' else f'{field}: {message}'
    if isinstance(data, list) and data:
        return first_message(data[0])
    return str(data)


def api_exception_handler(exc, context):
    if isinstance(exc, ProtectedError):
        used_by = next(iter(exc.protected_objects))._meta.verbose_name_plural
        exc = Conflict(f'It is still linked to {used_by} and cannot be deleted.')
    response = exception_handler(exc, context)
    if response is not None:
        data = response.data if isinstance(response.data, dict) else {'errors': response.data}
        response.data = {'error': first_message(response.data), **data}
    return response
