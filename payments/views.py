from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import Order
from .utils.razorpay_client import razorpay_client



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_order(request):
    product_id = request.data.get("product_id")
    amount = request.data.get("amount")  # in INR (₹)
    
    try:
        # Razorpay expects amount in paise
        razorpay_order = razorpay_client.order.create({
            "amount": int(float(amount) * 100),
            "currency": "INR",
            "payment_capture": "1"
        })

        # Save order in DB
        order = Order.objects.create(
            user=request.user,
            product_id=product_id,
            amount=amount,
            razorpay_order_id=razorpay_order["id"]
        )

        return Response({
            "order_id": razorpay_order["id"],
            "amount": razorpay_order["amount"],
            "currency": razorpay_order["currency"],
            "key": settings.RAZORPAY_KEY_ID,
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def verify_payment(request):
    from razorpay.errors import SignatureVerificationError
    data = request.data
    
    order_id = data.get("order_id")
    payment_id = data.get("payment_id")
    signature = data.get("signature")

    try:
        # Verify signature
        params_dict = {
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature
        }
        razorpay_client.utility.verify_payment_signature(params_dict)

        # Update order as paid
        order = Order.objects.get(razorpay_order_id=order_id)
        order.razorpay_payment_id = payment_id
        order.razorpay_signature = signature
        order.paid = True
        order.save()

        return Response({"status": "Payment successful"}, status=status.HTTP_200_OK)
    except SignatureVerificationError:
        return Response({"error": "Payment verification failed"}, status=status.HTTP_400_BAD_REQUEST)
