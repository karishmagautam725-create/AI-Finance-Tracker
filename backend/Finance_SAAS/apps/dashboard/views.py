
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from services.dashboard_services import get_dashboard_data
# Create your views here.
class DashboardView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self,request):
        data=get_dashboard_data(request.user)
        return Response(data)