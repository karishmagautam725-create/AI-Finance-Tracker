
import logging
from celery import shared_task
from django.db.models import Sum, Q
from decimal import Decimal
from apps.finance.models import Transaction,Category

logger = logging.getLogger(__name__)

@shared_task(autoretry_for=("Exception"), retry_kwargs={"max_retries": 3}, retry_backoff=True)
def analyze_spending(user_id):

    transactions=Transaction.objects.filter(user_id=user_id)
    totals=transactions.aggregate(
             total_expenses=Sum("amount",filter=Q(category__type=Category.EXPENSE)),
             total_income=Sum("amount",filter=Q(category__type=Category.INCOME))
         )
    
    expense = totals["total_expenses"] or Decimal("0.00")
    income=totals["total_income"] or Decimal("0.00")
    balance=income-expense
    logger.info("Spending analysis completed for user %s",user_id,)
    result = {
        "user_id": str(user_id),
        "total_income": str(income),
        "total_expenses": str(expense),
        "balance": str(balance),
    }
    return result