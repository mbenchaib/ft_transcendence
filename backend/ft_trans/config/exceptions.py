from rest_framework.views import exception_handler


# first readable message of a drf error body: {"detail": ...}, {"field": [...]} or [...]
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


# same body as drf, plus "error" with one message, like the auth views ({"error": "..."})
def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        data = response.data if isinstance(response.data, dict) else {'errors': response.data}
        response.data = {'error': first_message(response.data), **data}
    return response
