from rest_framework import serializers
from .models import Product
from categories.serializers import CategorySerializer


class ProductListSerializer(serializers.ModelSerializer):
    """Serializer for Product list view - minimal fields"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'stock', 'image_url', 'category_name']
        read_only_fields = ['id']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for Product with category details"""
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'price', 'stock', 
            'image_url', 'category', 'category_id', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CreateProductSerializer(serializers.ModelSerializer):
    """Serializer for creating a product"""
    category_id = serializers.IntegerField(required=True)
    
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock', 'image_url', 'category_id']
        extra_kwargs = {
            'name': {'required': True},
            'price': {'required': True, 'min_value': 0},
            'stock': {'required': True, 'min_value': 0},
            'description': {'required': False},
            'image_url': {'required': False},
        }
    
    def validate_category_id(self, value):
        from categories.models import Category
        if not Category.objects.filter(id=value).exists():
            raise serializers.ValidationError("Category with this ID does not exist")
        return value
    
    def create(self, validated_data):
        category_id = validated_data.pop('category_id')
        from categories.models import Category
        category = Category.objects.get(id=category_id)
        product = Product.objects.create(category=category, **validated_data)
        return product


class UpdateProductSerializer(serializers.ModelSerializer):
    """Serializer for updating a product"""
    category_id = serializers.IntegerField(required=False)
    
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock', 'image_url', 'category_id']
        extra_kwargs = {
            'name': {'required': False},
            'price': {'required': False, 'min_value': 0},
            'stock': {'required': False, 'min_value': 0},
            'description': {'required': False},
            'image_url': {'required': False},
        }
    
    def validate_category_id(self, value):
        from categories.models import Category
        if not Category.objects.filter(id=value).exists():
            raise serializers.ValidationError("Category with this ID does not exist")
        return value
    
    def update(self, instance, validated_data):
        category_id = validated_data.pop('category_id', None)
        if category_id is not None:
            from categories.models import Category
            category = Category.objects.get(id=category_id)
            instance.category = category
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance