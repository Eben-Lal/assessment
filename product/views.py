from django.shortcuts import render
from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Product, Cart, Wishlist, Category
from .serializers import (
    ProductSerializer, 
    CartSerializer, 
    WishlistSerializer, 
    CategorySerializer
)

# Category
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [permissions.IsAdminUser()]  # only Admin can manage categories
        return [permissions.AllowAny()]        # Everyone can view


# Products
# views.py
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .models import ProductImage
from .serializers import ProductImageSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy", "upload_images"]:
            return [permissions.IsAdminUser()]  # only Admin
        return [permissions.AllowAny()]        # Everyone can view

    @action(
        detail=True,
        methods=["post"],
        url_path="upload_images",
        parser_classes=[MultiPartParser, FormParser]
    )
    def upload_images(self, request, pk=None):
        product = self.get_object()  # get product by ID
        images = request.FILES.getlist("images")  # get multiple uploaded files
        if not images:
            return Response({"error": "No images provided"}, status=status.HTTP_400_BAD_REQUEST)
        for img in images:
            ProductImage.objects.create(product=product, image=img)  # save each image
        return Response({"status": "images uploaded"}, status=status.HTTP_201_CREATED)

# Cart
class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["delete"])
    def remove(self, request, pk=None):
        cart_item = self.get_object()
        cart_item.delete()
        return Response({"message": "Removed from cart"})


# Wishlist
class WishlistViewSet(viewsets.ModelViewSet):
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["delete"])
    def remove(self, request, pk=None):
        wishlist_item = self.get_object()
        wishlist_item.delete()
        return Response({"message": "Removed from wishlist"})
