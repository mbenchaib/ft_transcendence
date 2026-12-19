from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .filters import UserFilter
from .models import User
from .serializers import EmployeeUpdateSerializer, UserSerializer


class EmployeesView(APIView):
    authentication_classes = [SessionAuthentication]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = UserFilter
    search_fields = ["first_name", "last_name", "email", "username"]
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        workers = User.objects.filter(boss=request.user)

        for backend in self.filter_backends:
            workers = backend().filter_queryset(request, workers, self)

        serializer = UserSerializer(workers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        emp = serializer.save(boss=request.user)
        return JsonResponse({"message": "User registered successfully.", "user_id": emp.id}, status=201)


class EmployeeDetailView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, IsAdminUser]

    def patch(self, request, employee_id):
        employee = get_object_or_404(User, id=employee_id, boss=request.user)
        serializer = EmployeeUpdateSerializer(employee, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        employee = serializer.save()

        if "is_active" in request.data:
            message = (
                "Employee account activated successfully."
                if employee.is_active
                else "Employee account deactivated successfully."
            )
        else:
            message = "Employee information updated successfully."

        return Response({
            "message": message,
            **EmployeeUpdateSerializer(employee).data,
        })

    def delete(self, request, employee_id):
        employee = get_object_or_404(User, id=employee_id, boss=request.user)
        employee.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
