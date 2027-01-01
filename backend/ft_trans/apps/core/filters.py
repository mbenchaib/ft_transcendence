from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter


# DRF's SearchFilter, but the API docs list the searched fields
class DescribedSearchFilter(SearchFilter):
    def get_schema_operation_parameters(self, view):
        fields = getattr(view, 'search_fields', None)
        if not fields:
            return []
        params = super().get_schema_operation_parameters(view)
        params[0]['description'] = f"Words to find in: {', '.join(fields)}."
        return params


# `?ordering=-year,registration`, only on the fields the view lists in `ordering_fields`
class DeclaredOrderingFilter(OrderingFilter):
    def get_schema_operation_parameters(self, view):
        fields = getattr(view, 'ordering_fields', None)
        if not fields:
            return []
        params = super().get_schema_operation_parameters(view)
        params[0]['description'] = (f"Sort by: {', '.join(fields)}. Prefix with `-` for descending; "
                                    'separate several with commas, e.g. `-year,registration`.')
        return params

    def get_valid_fields(self, queryset, view, context=None):
        if getattr(view, 'ordering_fields', None) is None:
            return []
        return super().get_valid_fields(queryset, view, context or {})

    def remove_invalid_fields(self, queryset, fields, view, request):
        valid = {name for name, _ in self.get_valid_fields(queryset, view, {'request': request})}
        invalid = [term for term in fields if term.lstrip('-') not in valid]
        if invalid:
            allowed = ', '.join(sorted(valid)) or 'none'
            raise ValidationError({self.ordering_param: f"Unknown field(s): {', '.join(invalid)}. Allowed: {allowed}."})
        return fields
