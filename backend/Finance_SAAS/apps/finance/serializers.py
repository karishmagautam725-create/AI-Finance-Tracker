from rest_framework import serializers

from .models import Category, Transaction

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Category
        fields=["id","user","name","type"]
        read_only_fields=["id","user"]

class TransactionSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.none(),
        source="category",
        write_only=True   
        )
    
    
    class Meta:
        model=Transaction
        fields=["id","amount","category","date","description","category_id"]
        read_only_fields = ["id"]
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request=self.context.get("request")
        if request:
            self.fields["category_id"].queryset=Category.objects.filter(user=request.user)

    def validate_amount(self,value):
        if value <=0:
            raise serializers.ValidationError("Transaction must be greater than 0")
        return value
