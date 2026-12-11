from apps.finance.models import Transaction,Category
from decimal import Decimal

from django.db.models import Sum, Q
from rest_framework.exceptions import ValidationError



def create_transaction(user,category,amount,date,description):
    transaction=Transaction.objects.create(
        user=user,
        category=category,
        amount=amount,
        date=date,
        description=description
    )
    return transaction

def get_available_balance(user,exclude_transaction=None):
    transactions=Transaction.objects.filter(user=user)
    if exclude_transaction is not None:
          transactions=transactions.exclude(pk=exclude_transaction.pk)
    totals=transactions.aggregate(
         total_income=Sum(
              "amount",
              filter=Q(category__type=Category.INCOME)
         ),
         total_expenses=Sum(
              "amount",
              filter=Q(category__type=Category.EXPENSE)
         )
    )
    income=totals["total_income"] or Decimal(0.00)
    expenses=totals["total_expenses"] or Decimal(0.00)
    return income-expenses

def validate_transaction_balance(user,amount,category,instance=None):
     available_balance=get_available_balance(user,exclude_transaction=instance)

     if category.type == Category.INCOME:
          projected_balance=available_balance+amount

     else:
          projected_balance=available_balance-amount
    
     
     if projected_balance<0:
          raise ValidationError(
               {
            "amount": (
                f"Insufficient balance. "
                f"Available balance: Rs. {available_balance}. "
                f"Projected balance: Rs. {projected_balance}."
            )
        }
          )
     return projected_balance