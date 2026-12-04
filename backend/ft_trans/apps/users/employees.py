from .imports import *

class EmployeesView(APIView):
    
    authentication_classes = [SessionAuthentication]

    def get_permissions(self):
        if self.request.method in ['POST', 'GET']:
            return [IsAuthenticated(), IsAdminUser()]

        return [IsAuthenticated()]

    def get(self, request):
        workers = request.user.workers.all()
        data = [
            {
                "id": worker.id,
                "first_name": worker.first_name,
                "boss": worker.boss.first_name,
                "status": worker.is_active,
            }
            for worker in workers
        ]
        return Response({"workers": data})

    def post(self, request):
        first_name = request.data.get('first_name')
        last_name = request.data.get('last_name')
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password or not first_name or not last_name:
            return JsonResponse({"error": "All fields are required."}, status=400)
    
        try:
            emp = User.objects.create_user(username=email, email=email, password=password, last_name=last_name, first_name=first_name, boss=request.user)
        except IntegrityError:
                return JsonResponse({"error": "Email already registered."}, status=409)
    
        return JsonResponse({"message": "User registered successfully.", "user_id": emp.id}, status=201)