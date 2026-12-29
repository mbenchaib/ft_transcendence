from django.urls import path

from .employees import EmployeeDetailView, EmployeesView


urlpatterns = [
    path('', EmployeesView.as_view(), name='EmployeesView'),
    path('<int:employee_id>/', EmployeeDetailView.as_view(), name='EmployeeDetailView'),
]
