from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.company.mixins import PermissionRequiredMixin

from .search import search_all


class SearchQuerySerializer(serializers.Serializer):
    q = serializers.CharField(min_length=2, max_length=100, help_text='At least 2 characters.')
    limit = serializers.IntegerField(min_value=1, max_value=20, default=5, help_text='Results per section.')


class SearchResultSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    label = serializers.CharField()
    detail = serializers.CharField()


class SearchSectionSerializer(serializers.Serializer):
    results = SearchResultSerializer(many=True)
    has_more = serializers.BooleanField()


class SearchResponseSerializer(serializers.Serializer):
    """One key per section the user may see; a section the user has no permission for is absent."""

    vehicles = SearchSectionSerializer(required=False)
    owners = SearchSectionSerializer(required=False)


class GlobalSearchView(PermissionRequiredMixin, APIView):
    """The search bar: search every section the user may see at once."""

    required_permissions = {'get': None}

    @extend_schema(parameters=[SearchQuerySerializer], responses=SearchResponseSerializer)
    def get(self, request):
        params = SearchQuerySerializer(data=request.query_params)
        params.is_valid(raise_exception=True)
        return Response(search_all(request.user, params.validated_data['q'], params.validated_data['limit']))
