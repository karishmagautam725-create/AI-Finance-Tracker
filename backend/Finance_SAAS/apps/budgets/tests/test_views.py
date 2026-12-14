from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from unittest.mock import patch
from django.test import override_settings
from rest_framework import status
from rest_framework.reverse import reverse


from apps.finance.models import Category, Budget,Transaction
User=get_user_model()
class BudgetViewsTest(APITestCase):
    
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
    def test_create_budget(self):
         data={
              "category":str(self.expense_category.id),
              "amount": "10000.00",
               "month": 12,
              "year": 2026
         }
         url=reverse("budget-list")
         response=self.client.post(url,data,format="json")
         self.assertEqual(response.status_code,status.HTTP_201_CREATED)
         budget = Budget.objects.get(user=self.user)
         self.assertEqual(budget.amount, Decimal("10000.00"))
         self.assertEqual(budget.category, self.expense_category)
         self.assertEqual(budget.user, self.user)
         self.assertEqual(Budget.objects.filter(user=self.user).count(), 1)

         self.assertEqual(response.data["month"], 12)
         self.assertEqual(response.data["year"], 2026)
         self.assertEqual(Decimal(response.data["remaining_budget"]),Decimal("10000.00"))
    def test_list_budgets(self):
         
         Budget.objects.create(user=self.user,category=self.expense_category, amount=Decimal("10000.00"),month = 12,
              year=2026)
         another_category = Category.objects.create(
                 user=self.user,
                 name="Transport",
                 type=Category.EXPENSE
                 )
         Budget.objects.create(user=self.user,category=another_category,amount=Decimal("5000.00"),month=12,year=2026)
         another_user = User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )
         another_user_category = Category.objects.create(
        user=another_user,
        name="Shopping",
        type=Category.EXPENSE
    )
         Budget.objects.create(
        user=another_user,
        category=another_user_category,
        amount=Decimal("8000.00"),
        month=12,
        year=2026
    )
         url=reverse("budget-list")
         response=self.client.get(url)
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         results=response.data
         if isinstance(response.data,dict) and "results" in response.data:
              results=response.data["results"]
         self.assertEqual(len(results), 2)
         category_ids = [str(item["category"]) for item in results]
         self.assertIn(str(self.expense_category.id), category_ids)
         self.assertIn(str(another_category.id), category_ids)
         self.assertNotIn(str(another_user_category.id), category_ids)
    def test_retrive_budget(self):
         budget=Budget.objects.create(
              user=self.user,
              category=self.expense_category, 
              amount=Decimal("10000.00"),
              month = 12,
              year=2026
              )
         url=reverse("budget-detail",kwargs={"pk":budget.id})
         response=self.client.get(url)
         self.assertEqual(response.status_code,status.HTTP_200_OK)
         self.assertEqual(response.data["category"],self.expense_category.id)
         self.assertEqual(response.data["amount"],"10000.00")
    def test_update_budget(self):
         budget=Budget.objects.create(
              user=self.user,
              category=self.expense_category, 
              amount=Decimal("10000.00"),
              month = 12,
              year=2026
              )
         url=reverse("budget-detail",kwargs={"pk":budget.id})
         data={
              "category":str(self.expense_category.id),
              "amount":Decimal("15000.00"),
              "month" : 12,
              "year":2026
         }
         response=self.client.put(url,data,format="json")
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         budget.refresh_from_db()
         self.assertEqual(budget.amount,Decimal("15000.00"))
         self.assertEqual(budget.month, 12)
         self.assertEqual(budget.year, 2026)
         self.assertEqual(budget.user, self.user)
    def test_partial_update_budget(self):
         budget=Budget.objects.create(
              user=self.user,
              category=self.expense_category, 
              amount=Decimal("10000.00"),
              month = 12,
              year=2026
              )
         url=reverse("budget-detail",kwargs={"pk":budget.id})
         data={
              "amount":Decimal("15000.00"),    
         }
         response=self.client.patch(url,data,format="json")
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         budget.refresh_from_db()
         self.assertEqual(budget.amount,Decimal("15000.00"))
         self.assertEqual(budget.month, 12)
         self.assertEqual(budget.year, 2026)
         self.assertEqual(budget.user, self.user)
    def test_delete_budget(self):
         budget=Budget.objects.create(
              user=self.user,
              category=self.expense_category, 
              amount=Decimal("10000.00"),
              month = 12,
              year=2026
              )
         url=reverse("budget-detail",kwargs={"pk":budget.id})
         response=self.client.delete(url)
         self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
         self.assertFalse(Budget.objects.filter(id=budget.id).exists())


    def test_unauthenticated_user_cannot_access_budgets(self):
         
         self.client.force_authenticate(user=None)
         url=reverse("budget-list")
         response=self.client.get(url)
         self.assertIn(response.status_code,
        [
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN
        ]
    )
    def test_user_cannot_retrieve_another_users_budget(self):
         another_user = User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )

         another_user_category = Category.objects.create(
        user=another_user,
        name="Shopping",
        type=Category.EXPENSE
    )
         budget = Budget.objects.create(
        user=another_user,
        category=another_user_category,
        amount=Decimal("8000.00"),
        month=12,
        year=2026
    ) 
         url = reverse(
        "budget-detail",
        kwargs={"pk": budget.id}
    )
         response = self.client.get(url)
         self.assertEqual(response.status_code,status.HTTP_404_NOT_FOUND)
    
    
    def test_user_cannot_update_another_users_budget(self):
         another_user = User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )
         another_user_category = Category.objects.create(
        user=another_user,
        name="Shopping",
        type=Category.EXPENSE
    )
         budget = Budget.objects.create(
        user=another_user,
        category=another_user_category,
        amount=Decimal("8000.00"),
        month=12,
        year=2026
    ) 
         url = reverse(
        "budget-detail",
        kwargs={"pk": budget.id}
    )
         data={
              "category":str(self.expense_category.id),
              "amount":Decimal("15000.00"),
              "month" : 12,
              "year":2026
         }
         response=self.client.put(url,data,format="json")
         self.assertEqual(response.status_code,status.HTTP_404_NOT_FOUND)
         budget.refresh_from_db()
         self.assertEqual(budget.amount,Decimal("8000.00"))
         self.assertEqual(budget.user, another_user)
    def test_user_cannot_delete_another_users_budget(self):
         another_user = User.objects.create_user(
        email="another@example.com",
        password="testpassword123"
    )
         another_user_category = Category.objects.create(
        user=another_user,
        name="Shopping",
        type=Category.EXPENSE
    )
         budget = Budget.objects.create(
        user=another_user,
        category=another_user_category,
        amount=Decimal("8000.00"),
        month=12,
        year=2026
    ) 
         url = reverse(
        "budget-detail",
        kwargs={"pk": budget.id}
    )
         response=self.client.delete(url)
         self.assertEqual(response.status_code,status.HTTP_404_NOT_FOUND)
         self.assertTrue(Budget.objects.filter(id=budget.id).exists())





         
         
         
         



         