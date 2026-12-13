from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError

from apps.finance.models import Category,Transaction
from apps.finance.serializers import TransactionSerializer
from types import SimpleNamespace
from datetime import date
User = get_user_model()

class TransactionSerializerTest(TestCase):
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
     def test_valid_transaction_data(self):
         Transaction.objects.create(
    user=self.user,
    category=self.income_category,
    amount=Decimal("10000.00"),
    date="2026-12-11",
    description="Salary"
)
         request=SimpleNamespace(user=self.user)
         data = {
        "amount": Decimal("2000.00"),
        "category_id": self.expense_category.id,
        "date": "2026-12-11",
        "description": "Lunch"
    }
         serializer=TransactionSerializer(data=data,context={"request":request})
         self.assertTrue(serializer.is_valid())
        #  self.assertIn("amount", serializer.errors)
     def test_amount_must_be_positive(self):
         request=SimpleNamespace(user=self.user)
         data = {
        "amount": Decimal("-2000.00"),
        "category_id": self.expense_category.id,
        "date": "2026-12-11",
        "description": "Lunch"
    }
         serializer=TransactionSerializer(data=data,context={"request":request})
         self.assertFalse(serializer.is_valid())
         self.assertIn("amount", serializer.errors)

     def test_category_must_belong_to_user(self):
         another_user=User.objects.create(
             email="another@example.com",
            password="testpassword123"
         )
         another_category = Category.objects.create(
        user=another_user,
        name="Travel",
        type=Category.EXPENSE
    )
         request=SimpleNamespace(user=self.user)
         data={
             "amount": Decimal("1000.00"),
             "category_id":another_category.id,
              "date": "2026-12-11",
          "description": "Travel expense"
         }
         serializer=TransactionSerializer(data=data,context={"request":request})
         self.assertFalse(serializer.is_valid())
         self.assertIn("category_id", serializer.errors)
     def test_expense_exceeds_balance(self):
            Transaction.objects.create(
                  user=self.user,
                category=self.income_category,
                amount=Decimal("10000.00"),
              date="2026-12-11",
              description="Salary"
            )
            request=SimpleNamespace(user=self.user)
            data={
                "amount":Decimal("150000"),
                "category_id":self.expense_category.id,
              "date": "2026-12-11",
              "description": "Travel expense"
            }
            serializer=TransactionSerializer(data=data,context={"request":request})
            self.assertFalse(serializer.is_valid())
            self.assertIn("amount", serializer.errors)
            self.assertIn("Insufficient balance",str(serializer.errors["amount"])
)

     def test_income_reduction_below_zero(self):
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
                amount=Decimal("7000.00"),
              date="2026-12-11",
              description="Salary"
            )
          
          request = SimpleNamespace(user=self.user)
          data={
               "amount":Decimal("5000"),
                "category_id":self.income_category.id,
              "date": "2026-12-11",
              "description": "Updated Salary"
              
         }
          serializer=TransactionSerializer(
               instance=income,
               data=data,
               context={"request":request}
          )
          self.assertFalse(serializer.is_valid())
          self.assertIn("amount", serializer.errors)
          self.assertIn("Insufficient balance",str(serializer.errors["amount"]))
     
         
     def test_partial_update_preserves_existing_values(self):
           income = Transaction.objects.create(
        user=self.user,
        category=self.income_category,
        amount=Decimal("10000.00"),
        date="2026-12-11",
        description="December Salary"
    )
           request = SimpleNamespace(user=self.user)
           data = {
        "description": "Updated December Salary"
    }
           serializer = TransactionSerializer(
        instance=income,
        data=data,
        context={"request": request},
        partial=True
    )
           is_valid = serializer.is_valid()
           self.assertTrue(is_valid, serializer.errors)
           self.assertEqual(serializer.validated_data["description"],"Updated December Salary")
           self.assertEqual( serializer.validated_data.get("amount", income.amount),Decimal("10000.00"))

           self.assertEqual(serializer.validated_data.get("category", income.category),self.income_category)
           self.assertEqual(income.amount, Decimal("10000.00"))
           self.assertEqual(income.category, self.income_category)
