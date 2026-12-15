from apps.finance.models import Budget, Transaction
from django.db.models import Sum
from decimal import Decimal
def check_budget(user,category,date):
    try:
        budget=Budget.objects.get(user=user,category=category,month=date.month,year=date.year)
    except Budget.DoesNotExist:
        return None
    
    spent=Transaction.objects.filter(user=user,category=category,date__month=date.month,date__year=date.year).aggregate(total=Sum("amount"))["total"] or 0
    if spent >= budget.amount:
        return "Budget Limit Exceed"
    if spent >= budget.amount*Decimal("0.8"):
        return "Warning:80 % budget is used"
    return None