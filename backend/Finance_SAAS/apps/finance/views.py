
from rest_framework.viewsets import ModelViewSet

from .task import analyze_spending
from services.budget_services import check_budget
# from rest_framework import filters
# from django_filters.rest_framework import DjangoFilterBackend
from .serializers import CategorySerializer, TransactionSerializer
from rest_framework.permissions import IsAuthenticated
from .models import Category, Transaction
from django.db import transaction

# Create your views here.

class CategoryViewSet(ModelViewSet):
    
    serializer_class=CategorySerializer
    permission_classes=[IsAuthenticated]
    def get_queryset(self):
         return Category.objects.filter(user=self.request.user).select_related('user')
    def perform_create(self,serializer):
         serializer.save(user=self.request.user)


    
class TransactionViewSet(ModelViewSet):
    
    serializer_class=TransactionSerializer
    permission_classes=[IsAuthenticated]
    # Filter &search
    # filter_backends=[DjangoFilterBackend,filters.OrderingFilter,filters.SearchFilter]
    # filterset_fields=['category_id','type','date']
    # ordering_fields=['amount','date']
    # search_fields=['description']
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).select_related('category')
    
    def create(self,request,*args,**kwargs):
        response=super().create(request,*args,**kwargs)
        response.data["warning"] = getattr(self,"_budget_warning",None)
        return response
    
    def perform_create(self,serializer):
        transactions=serializer.save(user=self.request.user)
        transaction.on_commit(
          lambda: analyze_spending.delay(self.request.user.id)
         )
       
        self._budget_warning=check_budget(
             user=self.request.user,
             category=transactions.category,
             date=transactions.date,
        )
        
  