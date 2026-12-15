from django.test import TestCase
from django.contrib.auth import get_user_model
from datetime import date
from decimal import Decimal

from apps.finance.models import Category, Budget, Transaction
from services.budget_services import check_budget

User = get_user_model()

class CheckBudgetServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
        )

        self.expense_category = Category.objects.create(
            user=self.user,
            name="Food",
            type=Category.EXPENSE
        )

        self.budget = Budget.objects.create(
            user=self.user,
            category=self.expense_category,
            amount=Decimal("10000.00"),
            month=12,
            year=2026
        )
    def test_no_warning_below_80_percent(self):
        Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("5000.00"),
        date=date(2026, 12, 5),
        description="Groceries"
    )
        warning=check_budget(
            user=self.user,
            category=self.expense_category,
            date=date(2026, 12, 5)
        )
        self.assertIsNone(warning)
    def test_budget_warning_at_80_percent(self):
         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("8000.00"),
        date=date(2026, 12, 5),
        description="Groceries"
    )

         warning = check_budget(
        user=self.user,
        category=self.expense_category,
        date=date(2026, 12, 5)
    )

         self.assertEqual(
        warning,
        "Warning:80 % budget is used"
    )
    def test_budget_warning_when_exceeded(self):
         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("12000.00"),
        date=date(2026, 12, 5),
        description="Groceries"
    )

         warning = check_budget(
        user=self.user,
        category=self.expense_category,
        date=date(2026, 12, 5)
    )

         self.assertEqual(
        warning,
        "Budget Limit Exceed"
    )

