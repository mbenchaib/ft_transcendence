from django.contrib.auth import logout
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .serializers import UserSerializer


class UserAccountView(APIView):
	authentication_classes = [SessionAuthentication]

	def get_permissions(self):
		if self.request.method == "DELETE":
			return [IsAuthenticated(), IsAdminUser()]
		return [IsAuthenticated()]

	def get(self, request):
		serializer = UserSerializer(request.user)
		return Response(serializer.data, status=status.HTTP_200_OK)

	def patch(self, request):
		serializer = UserSerializer(
			request.user,
			data=request.data,
			partial=True,
		)
		serializer.is_valid(raise_exception=True)
		serializer.save()
		return Response(serializer.data, status=status.HTTP_200_OK)

	def delete(self, request):
		user = request.user
		logout(request)
		user.delete()
		return Response(status=status.HTTP_204_NO_CONTENT)
