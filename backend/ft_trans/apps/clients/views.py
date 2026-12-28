from django.db import IntegrityError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import ClientFilter
from .models import Client
from .serializers import ClientSerializer


class ClientView(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                 mixins.UpdateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    serializer_class = ClientSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = ClientFilter
    search_fields = [
        "first_name",
        "last_name",
        "email",
        "phone",
        "lacart",
        "passport",
        "driver_licence",
    ]
    lookup_url_kwarg = "client_id"

    # helper function that take clients linked to the owner set and applie to it filter param
    def filter_queryset(self, queryset):
        if self.action != "list":
            return queryset
        return super().filter_queryset(queryset)

    # get the owner of the user who request
    def get_owner(self):
        if self.request.user.is_staff:
            return self.request.user
        return self.request.user.boss

    # get all clients linked to the owner
    def get_queryset(self):
        owner = self.get_owner()
        if owner is None:
            return Client.objects.none()
        return Client.objects.filter(owner=owner)

    # this view list client the owner have and applie filter param
    def list(self, request, *args, **kwargs):
        if self.get_owner() is None:
            return Response(
                {"error": "Your account has no boss."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().list(request, *args, **kwargs)

    # this view retrieve the client request by it id
    def retrieve(self, request, *args, **kwargs):
        if self.get_owner() is None:
            return Response(
                {"error": "Your account has no boss."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().retrieve(request, *args, **kwargs)

    # this view create new client record in database
    def create(self, request, *args, **kwargs):
        owner = self.get_owner()
        if owner is None:
            return Response(
                {"error": "Your account has no boss."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response(
                {"error": "A client with that data already exists."},
                status=status.HTTP_409_CONFLICT,
            )

    def perform_create(self, serializer):
        serializer.save(owner=self.get_owner())

    # this view it for update the client information that specefied by his id
    def partial_update(self, request, *args, **kwargs):
        if self.get_owner() is None:
            return Response(
                {"error": "Your account has no boss."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            return super().partial_update(request, *args, **kwargs)
        except IntegrityError:
            return Response(
                {"error": "A client with that data already exists."},
                status=status.HTTP_409_CONFLICT,
            )

    # this view delete the client record specefied by his id from the database
    def destroy(self, request, *args, **kwargs):
        if self.get_owner() is None:
            return Response(
                {"error": "Your account has no boss."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)
