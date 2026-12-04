from django.urls import path, include
from . import employees, views, tokens

urlpatterns = [
    path('csrf', views.get_csrf, name='get_csrf'),
    path('register', views.register, name='register'),
    path('login', views.login_view, name='login_view'),
    path('logout', views.logout_view, name='logout_view'),
    path('password/reset/', tokens.pass_reset, name='pass_reset'),
    path('password/reset/confirm/', tokens.rest_confirm, name='rest_confirm'),
    path('employees/', employees.EmployeesView.as_view(), name='EmployeesView'),
]