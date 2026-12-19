from django.contrib.auth import logout
from rest_framework import serializers, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .serializers import OwnerProfileSerializer


class OwnerAccountView(APIView):
	authentication_classes = [SessionAuthentication]
	permission_classes = [IsAuthenticated, IsAdminUser]

	def get_permissions(self):
		if self.request.method == "DELETE":
			return [IsAuthenticated(), IsAdminUser()]
		return [IsAuthenticated()]

	def get(self, request):
		serializer = OwnerProfileSerializer(request.user)
		return Response(serializer.data, status=status.HTTP_200_OK)

	def patch(self, request):
		serializer = OwnerProfileSerializer(request.user, data=request.data, partial=True)
		serializer.is_valid(raise_exception=True)
		owner = serializer.save()
		return Response(serializer.data, status=status.HTTP_200_OK)

	def delete(self, request):
		owner = request.user
		logout(request)
		owner.delete()
		return Response(status=status.HTTP_204_NO_CONTENT)
