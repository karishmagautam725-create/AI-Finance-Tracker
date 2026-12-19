from django.test import TestCase
from decimal import Decimal
from django.contrib.auth import get_user_model
from apps.finance.models import Transaction,Category
from services.transaction_services import get_available_balance,validate_transaction_balance
from rest_framework.exceptions import ValidationError

User=get_user_model()

class TransactionServiceTest(TestCase):
    def setUp(self):
        self.user=User.objects.create(
            email="test@example.com",
            password="testpassword123"
        )
        self.income_category=Category.objects.create(
            user=self.user,
            name="Salary",
            type=Category.INCOME
        )
        self.expense_category = Category.objects.create(
            user=self.user,
            name="Food",
            type=Category.EXPENSE
        )
    def test_check_balance_with_no_transaction(self):
        balance=get_available_balance(self.user)
        self.assertEqual(balance,Decimal(0.00))

    def test_balance_with_income_and_expenses(self):
        Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("10000.00"),
            date="2026-12-11",
            description="Salary"
        )
        Transaction.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("2000.00"),
            date="2026-12-11",
            description="Food"
        )
        balance=get_available_balance(user=self.user)
        self.assertEqual(balance, Decimal("8000.00"))

    def test_balance_with_only_income(self):
        Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("10000.00"),
            date="2026-12-11",
            description="Salary"
        )
        balance=get_available_balance(user=self.user)
        self.assertEqual(balance,Decimal("10000.00"))

    def test_balance_with_only_expenses(self):
        Transaction.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("2000.00"),
            date="2026-12-11",
            description="Food"
        )
        balance=get_available_balance(user=self.user)
        self.assertEqual(balance,Decimal("-2000.00"))
    def test_balance_excludes_transaction(self):
         Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-11",
        description="Salary"
    )

    # Arrange: create an expense transaction
         food_transaction = Transaction.objects.create(
          user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-11",
        description="Food"
    )
         balance=get_available_balance(user=self.user,exclude_transaction=food_transaction)
         self.assertEqual(balance, Decimal("10000.00"))

    def test_expense_within_available_balance(self):
        Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-11",
        description="Salary"
    )
        projected_balance=validate_transaction_balance(user=self.user,amount=Decimal("3000.00"),category=self.expense_category)
        self.assertEqual(
        projected_balance,
        Decimal("7000.00")
    )
    def test_expense_exceeds_available_balance(self):
         Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-11",
        description="Salary"
    )
         with self.assertRaises(ValidationError):
             validate_transaction_balance(user=self.user,amount=Decimal("30000.00"),category=self.expense_category)

         
    def test_income_reduction_below_zero(self):
              income=Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("10000.00"),
            date="2026-12-11",
            description="Salary"
        )
              Transaction.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("7000.00"),
            date="2026-12-11",
            description="Food"
        )
              with self.assertRaises(ValidationError):
                   validate_transaction_balance(user=self.user,amount=Decimal("5000.00"),category=self.income_category,instance=income)
        
    def test_update_transaction_balance(self):
        income=Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("10000.00"),
            date="2026-12-11",
            description="Salary"
        )
        expense=Transaction.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("2000.00"),
            date="2026-12-11",
            description="Food"
        )
        projected_balance=validate_transaction_balance(user=self.user,amount=Decimal("5000.00"),category=self.expense_category,instance=expense)
        self.assertEqual(projected_balance,Decimal("5000.00"))

     


