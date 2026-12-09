from rest_framework import serializers
from django.db.models import Sum
from apps.finance.models import Budget, Category, Transaction

class BudgetSerializer(serializers.ModelSerializer):
    remaining_budget=serializers.SerializerMethodField()
    category=serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.none()
    )
    class Meta:
        model=Budget
        fields=[
            "id",
            "category",
            "amount",
            "month",
            "year",
            "remaining_budget"
        ]
        read_only_fields=["id","remaining_budget"]

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        request=self.context.get("request")
        if request:
            self.fields["category"].queryset=Category.objects.filter(
                user=request.user,
                type=Category.EXPENSE
            )
    def validate_amount(self,value):
        if value <=0:
             raise serializers.ValidationError("Budget Amount must be greater than 0")
        return value
    def get_remaining_budget(self,obj):
        transactions=Transaction.objects.filter(
            user=obj.user,
            category=obj.category,
            date__month=obj.month,
            date__year=obj.year,
            category__type="expense"
        )
       
        spent=( transactions.aggregate(total=Sum("amount"))["total"] or 0)
        return obj.amount-spent