from rest_framework import serializers
from .models import Order

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "product",
            "amount",
            "razorpay_order_id",
            "razorpay_payment_id",
            "razorpay_signature",
            "paid",
            "created_at",
        ]
        read_only_fields = [
            "razorpay_order_id",
            "razorpay_payment_id",
            "razorpay_signature",
            "paid",
            "created_at",
        ]
