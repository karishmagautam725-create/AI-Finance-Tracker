from apps.finance.task import analyze_spending

from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model

from apps.finance.models import Transaction, Category
User=get_user_model()

class AnalyzeSpendingTaskTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="testuser@gmail.com",
            password="testpass123"
        )
        self.income_category = Category.objects.create(
            user=self.user,
            name="Salary",
            type=Category.INCOME
        )

        self.expense_category = Category.objects.create(
            user=self.user,
            name="Food",
            type=Category.EXPENSE
        )
    def  test_analyze_spending_calculates_income(self):
         Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("50000.00"),
            date="2026-12-19",
            description="Monthly salary"
        )
         result=analyze_spending.apply(args=[self.user.id]).get()
         self.assertEqual(Decimal(result["total_income"]),
            Decimal("50000.00"))
    def test_analyze_spending_calculates_expenses(self):
        Transaction.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("10000.00"),
            date="2026-12-19",
            description="Food"
        )
        result=analyze_spending.apply(args=[self.user.id]).get()
        self.assertEqual(Decimal(result["total_expenses"]),Decimal("10000"))
    def test_analyze_spending_calculates_balance(self):
        Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("50000.00"),
            date="2026-12-19",
            description="Monthly salary"
        )
        Transaction.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("10000.00"),
            date="2026-12-19",
            description="Food"
        )
        result=analyze_spending.apply(args=[self.user.id]).get()
        self.assertEqual(Decimal(result["balance"]),Decimal("40000"))
    def test_analyze_spending_with_no_transactions(self):
        result=analyze_spending.apply(args=[self.user.id]).get()
        self.assertEqual(Decimal(result["total_income"]),Decimal("0.00"))
        self.assertEqual(Decimal(result["total_expenses"]),Decimal("0.00"))
        self.assertEqual(Decimal(result["balance"]),Decimal("0.00"))




    

