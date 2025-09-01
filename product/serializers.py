from rest_framework import serializers
from .models import Product, ProductImage, Variant, Cart, Wishlist, Category


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id","product", "image"]

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]



class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variant
        fields = ["id", "size", "color", "stock"]


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)  # fetch images
    variants = VariantSerializer(many=True, required=False)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), 
        source="category", 
        write_only=True
    )

    class Meta:
        model = Product
        fields = [
            "id", 
            "name", 
            "description", 
            "price", 
            "stock", 
            "category", 
            "category_id", 
            "images", 
            "variants"
        ]

    def create(self, validated_data):
        images_data = validated_data.pop("images", [])
        variants_data = validated_data.pop("variants", [])
        product = Product.objects.create(**validated_data)

        for img in images_data:
            ProductImage.objects.create(product=product, **img)

        for var in variants_data:
            Variant.objects.create(product=product, **var)

        return product



class CartSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source="product", write_only=True)

    class Meta:
        model = Cart
        fields = ["id", "product", "product_id", "quantity"]

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1")
        return value

class WishlistSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source="product", write_only=True)

    class Meta:
        model = Wishlist
        fields = ["id", "product", "product_id"]
