from django.urls import path
from .views import ClientDetailView, ClientView


urlpatterns = [
    path("", ClientView.as_view({"get": "list", "post": "create"}), name="client-create"),
    path("<int:client_id>/", ClientDetailView.as_view({"get": "retrieve", "patch": "partial_update", "delete": "destroy"}), name="client-detail")
]