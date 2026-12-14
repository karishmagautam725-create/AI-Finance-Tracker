from rest_framework.routers import DefaultRouter
from .views import BudgetViewSet

router=DefaultRouter()
router.register(r'budget',BudgetViewSet,basename='budget')
urlpatterns = router.urls