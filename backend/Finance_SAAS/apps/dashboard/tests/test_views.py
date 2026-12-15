from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.reverse import reverse
from decimal import Decimal

from apps.finance.models import Category, Transaction

User = get_user_model()

class DashboardViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpassword123"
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

        self.client.force_authenticate(user=self.user)
    def test_dashboard_returns_correct_data(self):
        Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("50000.00"),
            date="2026-12-01",
            description="Monthly salary"
        )
        Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-05",
        description="Freelance income"
    )
        Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("5000.00"),
        date="2026-12-10",
        description="Groceries"
    )
        Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-12",
        description="Transport"
    )
        url=reverse("dashboard")
        response=self.client.get(url)
        self.assertEqual(response.status_code,status.HTTP_200_OK)
        self.assertEqual(response.data["total_income"], 60000.0)
        self.assertEqual(response.data["total_expense"],7000.0)
        self.assertEqual(response.data["balance"], 53000.0)

    def test_dashboard_returns_category_expenses(self):
         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("5000.00"),
        date="2026-12-01",
        description="Groceries"
    )

         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-05",
        description="Restaurant"
    )
         url=reverse("dashboard")
         response=self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         category_expenses=response.data["category_expenses"]
         self.assertEqual(len(category_expenses), 1)
         self.assertEqual(category_expenses[0]["category__name"],"Food")
         self.assertEqual(category_expenses[0]["total"],Decimal("7000.00"))
    def test_dashboard_returns_monthly_expenses(self):
         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("5000.00"),
        date="2026-12-01",
        description="Groceries"
    )

         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-15",
        description="Transport"
    )

    # January expenses
         Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("3000.00"),
        date="2027-01-10",
        description="Shopping"
    )
         url=reverse("dashboard")
         response=self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         monthly_expenses=response.data["monthly_expenses"]
         self.assertEqual(len(monthly_expenses),2)
         self.assertEqual(monthly_expenses[0]["total"],7000.0)
         self.assertEqual(monthly_expenses[1]["total"],3000.0)
    def test_dashboard_only_returns_current_user_data(self):
        Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("5000.00"),
        date="2026-12-01",
        description="My groceries"
    )
        another_user = User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )
        another_category = Category.objects.create(
        user=another_user,
        name="Shopping",
        type=Category.EXPENSE
    )
        Transaction.objects.create(
        user=another_user,
        category=another_category,
        amount=Decimal("20000.00"),
        date="2026-12-02",
        description="Another user's shopping"
    )
        url = reverse("dashboard")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_expense"],5000.00)
        self.assertEqual(response.data["balance"], -5000.0)
        self.assertEqual(response.data["category_expenses"][0]["category__name"], "Food")
    def test_unauthenticated_user_cannot_access_dashboard(self):
        self.client.force_authenticate(user=None)
        url = reverse("dashboard")
        response = self.client.get(url)

        self.assertEqual(
        response.status_code,
        status.HTTP_401_UNAUTHORIZED
    )
    def test_empty_dashboard_returns_zero_values(self):
        url = reverse("dashboard")
        response = self.client.get(url)

        self.assertEqual(
        response.status_code,
        status.HTTP_200_OK
    )

        self.assertEqual(response.data["total_income"], 0.0)
        self.assertEqual(response.data["total_expense"], 0.0)
        self.assertEqual(response.data["balance"], 0.0)

        self.assertEqual(response.data["monthly_expenses"], [])
        self.assertEqual(response.data["category_expenses"], [])
    