from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError
from decimal import Decimal

from apps.finance.models import Category, Budget,Transaction
from apps.budgets.serializers import BudgetSerializer

User = get_user_model()
class BudgetSerializerTest(TestCase):
      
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
    def test_budget_amount_must_be_greater_than_zero(self):
        data = {
        "category": str(self.expense_category.id),
        "amount": "0.00",
        "month": 12,
        "year": 2026
    }
        serializer=BudgetSerializer(data=data,context={"request":type("Request",(),{"user":self.user})()})
        self.assertFalse(serializer.is_valid())
        self.assertIn("amount", serializer.errors)

    def test_negative_budget_amount_is_invalid(self):
         data = {
        "category": str(self.expense_category.id),
        "amount": "-550.00",
        "month": 12,
        "year": 2026
    }
         serializer=BudgetSerializer(data=data,context={"request":type("Request",(),{"user":self.user})()})
         self.assertFalse(serializer.is_valid())
         self.assertIn("amount", serializer.errors)
    def test_only_expense_categories_allowed(self):
        income_category=Category.objects.create(
            user=self.user,
            name="Salary",
            type=Category.INCOME
        )
        data = {
        "category": str(income_category.id),
        "amount": "10000.00",
        "month": 12,
        "year": 2026
    }
        serializer=BudgetSerializer(data=data,context={"request":type("Request",(),{"user":self.user})()})
        self.assertFalse(serializer.is_valid())

        self.assertIn("category", serializer.errors)
    def test_user_cannot_use_another_users_category(self):
        another_user = User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )
        another_category = Category.objects.create(
        user=another_user,
        name="Shopping",
        type=Category.EXPENSE
    )
        data={
             "category": str(another_category.id),
             "amount": "10000.00",
             "month": 12,
             "year": 2026
        }
        serializer=BudgetSerializer(data=data,context={"request":type("Request",(),{"user":self.user})()})
        self.assertFalse(serializer.is_valid())
        self.assertIn("category", serializer.errors)

    def test_remaining_budget_calculation(self):
         budget = Budget.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("10000.00"),
        month=12,
        year=2026
    )
         Transaction.objects.create(
             user=self.user,
             category=self.expense_category,
             amount=Decimal("3000.00"),
             date="2026-12-05",
             description="Groceries"
         )
         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-10",
        description="Restaurant"
    )
         serializer=BudgetSerializer(instance=budget, context={
            "request": type(
                "Request",
                (),
                {"user": self.user}
            )()
        })
         self.assertEqual(serializer.data["remaining_budget"], Decimal("5000.00"))
    def test_remaining_budget_can_be_negative(self):
        budget = Budget.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("5000.00"),
        month=12,
        year=2026
    )
        Transaction.objects.create(
             user=self.user,
             category=self.expense_category,
             amount=Decimal("4000.00"),
             date="2026-12-05",
             description="Groceries"
         )
        Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-10",
        description="Restaurant"
    )
        serializer=BudgetSerializer(instance=budget, context={
            "request": type(
                "Request",
                (),
                {"user": self.user}
            )()
        })
        self.assertEqual(
        serializer.data["remaining_budget"],
        Decimal("-1000.00")
    )



