from decimal import Decimal
from unittest.mock import patch
from django.test import override_settings
from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.reverse import reverse
from services.transaction_services import get_available_balance


from apps.finance.models import Category, Transaction,Budget

User = get_user_model()

class TransactionAPITest(APITestCase):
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
        self.transaction_url = reverse("transaction-list")
    @patch("apps.finance.views.analyze_spending.delay")
    def test_create_transaction(self,mock_analyze):
        Transaction.objects.create(
            user=self.user,
            category=self.income_category,
            amount=Decimal("10000.00"),
            date="2026-12-11",
            description="Salary"
        )
        data={
            "amount":Decimal("7000"),
            "category_id":str(self.expense_category.id),
             "date": "2026-12-11",
             "description": "Lunch"
        }
        response=self.client.post(
            self.transaction_url,
            data,
            format="json",
        )
        self.assertEqual(response.status_code,status.HTTP_201_CREATED)
        self.assertEqual(Transaction.objects.filter(user=self.user).count(),2)
        mock_analyze.assert_called_once_with(self.user.id)
    def test_list_transactions(self):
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
          another_user=User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )
          another_category = Category.objects.create(
        user=another_user,
        name="Travel",
        type=Category.EXPENSE
    )
          Transaction.objects.create(
        user=another_user,
        category=another_category,
        amount=Decimal("3000.00"),
        date="2026-12-11",
        description="Travel"
    )
          response=self.client.get(self.transaction_url)
          self.assertEqual(response.status_code, status.HTTP_200_OK)
          self.assertEqual(len(response.data), 2)
          descriptions = [
        item["description"] for item in response.data
    ]
          self.assertIn("Salary", descriptions)
          self.assertIn("Food", descriptions)
          self.assertNotIn("Travel", descriptions)
    def test_retrieve_transaction(self):
         transaction=Transaction.objects.create(
              user=self.user,
              category=self.expense_category,
              amount=Decimal("2000.00"),
              date="2026-12-11",
              description="Lunch"
         )
         url=reverse(
              "transaction-detail",kwargs={"pk":transaction.id}
         )
         response=self.client.get(url)
         self.assertEqual(response.status_code,status.HTTP_200_OK)
         self.assertEqual(response.data["description"],"Lunch")
         self.assertEqual(Decimal(response.data["amount"]),Decimal("2000.00"))
         
    def test_update_transaction(self):
         Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-11",
        description="Salary"
    )
         transaction = Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-11",
        description="Lunch"
    )
         data = {
        "amount": Decimal("3000.00"),
        "category_id": str(self.expense_category.id),
        "date": "2026-12-11",
        "description": "Dinner"
    }
         url=reverse("transaction-detail",kwargs={"pk" : transaction.id})
         response= self.client.put(url,data,format="json")
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         transaction.refresh_from_db()
         self.assertEqual(transaction.amount,Decimal("3000.00"))
         self.assertEqual(transaction.description,"Dinner")
    def test_partial_update_transaction(self):
         Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-11",
        description="Salary"
    )
         transaction = Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-11",
        description="Lunch"
    )
         url=reverse("transaction-detail", kwargs={"pk": transaction.id})
         data = {"description": "Dinner"}
         response= self.client.patch(url , data , format="json")
         self.assertEqual(response.status_code, status.HTTP_200_OK)

         transaction.refresh_from_db()

         self.assertEqual(transaction.description, "Dinner")
         self.assertEqual(transaction.amount, Decimal("2000.00"))
         self.assertEqual(transaction.category, self.expense_category)
    def test_delete_transaction(self):
          transaction = Transaction.objects.create(
        user=self.user,
        category=self.expense_category,
        amount=Decimal("2000.00"),
        date="2026-12-11",
        description="Lunch"
    )
          url = reverse("transaction-detail", kwargs={"pk": transaction.id})
          response=self.client.delete(url)
          self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
          self.assertFalse(Transaction.objects.filter(id=transaction.id).exists())
    def test_user_cannot_retrieve_another_users_transaction(self):
         another_user=User.objects.create(
               email="another@example.com",
               password="testpassword123"
         )
         another_category = Category.objects.create(
                 user=another_user,
                 name="Travel",
                type=Category.EXPENSE
        )
         transaction = Transaction.objects.create(
              user=another_user,
              category=another_category,
              amount=Decimal("2000.00"),
              date="2026-12-11",
              description="Travel"
    )
         url=reverse(
        "transaction-detail",
        kwargs={"pk": transaction.id}
    )
         response=self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

         self.assertTrue(
        Transaction.objects.filter(id=transaction.id).exists()
    )
    def test_user_cannot_update_another_users_transaction(self):
         another_user=User.objects.create(
               email="another@example.com",
               password="testpassword123"
         )
         another_category = Category.objects.create(
                 user=another_user,
                 name="Travel",
                type=Category.EXPENSE
        )
         transaction = Transaction.objects.create(
              user=another_user,
              category=another_category,
              amount=Decimal("2000.00"),
              date="2026-12-11",
              description="Travel"
    )
         url=reverse(
        "transaction-detail",
        kwargs={"pk": transaction.id}
    )
         data = {
        "amount": "3000.00",
        "category_id": str(another_category.id),
        "date": "2026-12-11",
        "description": "Dinner"
    }
         response= self.client.put(url,data,format="json")
         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
         transaction.refresh_from_db()
         self.assertEqual(transaction.description, "Travel")

    def	test_user_cannot_delete_another_users_transaction(self):
         another_user=User.objects.create(
               email="another@example.com",
               password="testpassword123"
         )
         another_category = Category.objects.create(
                 user=another_user,
                 name="Travel",
                type=Category.EXPENSE
        )
         transaction = Transaction.objects.create(
              user=another_user,
              category=another_category,
              amount=Decimal("2000.00"),
              date="2026-12-11",
              description="Travel"
    )
         url=reverse(
        "transaction-detail",
        kwargs={"pk": transaction.id}
    )
         response= self.client.delete(url)
         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
         self.assertTrue(
    Transaction.objects.filter(id=transaction.id).exists()
)
    def test_update_expense_exceeding_balance(self):
        Transaction.objects.create(
              user=self.user,
              category=self.income_category,
              amount=Decimal("5000"),
              date="2026-12-11",
              description="Income"

         )
        transaction=Transaction.objects.create(
              user=self.user,
              category=self.expense_category,
              amount=Decimal("3000"),
              date="2026-12-11",
              description="Salary"

         )
        data = {
        "amount": Decimal("7000.00"),
        "category_id": str(self.expense_category.id),
        "date": "2026-12-11",
        "description": "Dinner"
    }
        url=reverse("transaction-detail",kwargs={"pk":transaction.id})
        response=self.client.patch(url,data,format="json")
        self.assertEqual(response.status_code,status.HTTP_400_BAD_REQUEST)
        self.assertIn("amount",response.data)
        transaction.refresh_from_db()

        self.assertEqual(transaction.amount, Decimal("3000.00"))
    def test_zero_balance_allowed(self):
         Transaction.objects.create(
              user=self.user,
              category=self.income_category,
              amount=Decimal("10000"),
              date="2026-12-11",
              description="Income"

         )
         transaction=Transaction.objects.create(
              user=self.user,
              category=self.expense_category,
              amount=Decimal("2000"),
              date="2026-12-11",
              description="Salary"

         )
         data = {
        "amount": Decimal("10000.00"),
        "category_id": str(self.expense_category.id),
        "date": "2026-12-11",
        "description": "Dinner"
    }
         url=reverse("transaction-detail",kwargs={"pk":transaction.id})
         response=self.client.patch(url,data,format="json")
         balance=get_available_balance(user=self.user)
         self.assertEqual(response.status_code,status.HTTP_200_OK)
         transaction.refresh_from_db()
         self.assertEqual(balance,Decimal("0.00"))
         self.assertEqual(transaction.amount, Decimal("10000.00"))
    def test_delete_income_updates_balance(self):
          income=Transaction.objects.create(
              user=self.user,
              category=self.income_category,
              amount=Decimal("10000"),
              date="2026-12-11",
              description="Income"

         )
          transaction=Transaction.objects.create(
              user=self.user,
              category=self.expense_category,
              amount=Decimal("3000"),
              date="2026-12-11",
              description="Salary"

         )
          url=reverse(
        "transaction-detail",
        kwargs={"pk": income.id}
    )
          response=self.client.delete(url)
          balance=get_available_balance(user=self.user)
          self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
          self.assertEqual(balance,Decimal("-3000.00"))
    def test_delete_expense_updates_balance(self):
          income=Transaction.objects.create(
              user=self.user,
              category=self.income_category,
              amount=Decimal("10000"),
              date="2026-12-11",
              description="Income"

         )
          transaction=Transaction.objects.create(
              user=self.user,
              category=self.expense_category,
              amount=Decimal("3000"),
              date="2026-12-11",
              description="Salary"

         )
          url=reverse(
        "transaction-detail",
        kwargs={"pk": transaction.id}
    )
          response=self.client.delete(url)
          balance=get_available_balance(user=self.user)
          self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
          self.assertEqual(balance,Decimal("10000.00"))

    @patch("apps.finance.views.analyze_spending.delay")
    def test_create_transaction_returns_budget_warning(self,mock_analyze):
           income=Transaction.objects.create(
              user=self.user,
              category=self.income_category,
              amount=Decimal("10000"),
              date="2026-12-11",
              description="Income"

         )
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
              amount=Decimal("6000"),
              date="2026-12-11",
              description="Previous Food expense"

         )

           data={
            "amount":Decimal("2500"),
            "category_id":str(self.expense_category.id),
             "date": "2026-12-11",
             "description": "Lunch"
        }
           response=self.client.post(
            self.transaction_url,
            data,
            format="json",
        )
           self.assertEqual(response.status_code,status.HTTP_201_CREATED)
           self.assertEqual(
    Transaction.objects.filter(user=self.user,description="Lunch").count(), 1)
           self.assertEqual(response.data["warning"],"Warning:80 % budget is used")
           mock_analyze.assert_called_once_with(self.user.id)

    @patch("apps.finance.views.analyze_spending.delay")
    def test_create_transaction_without_budget_warning(self,mock_analyze):
         income=Transaction.objects.create(
              user=self.user,
              category=self.income_category,
              amount=Decimal("10000"),
              date="2026-12-11",
              description="Income"

         )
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
              amount=Decimal("2000"),
              date="2026-12-11",
              description="Previous Food expense"

         )

         data={
            "amount":Decimal("500"),
            "category_id":str(self.expense_category.id),
             "date": "2026-12-11",
             "description": "Lunch"
        }
         response=self.client.post(self.transaction_url,data,format="json")
         self.assertEqual(response.status_code,status.HTTP_201_CREATED)
         self.assertEqual(Transaction.objects.filter(user=self.user,description="Lunch").count(), 1)
         self.assertEqual(response.data["warning"],None)
         mock_analyze.assert_called_once_with(self.user.id)

         



         
         

          

         


         
         


         
         
         





