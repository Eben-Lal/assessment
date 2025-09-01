from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSignupSerializer, OTPVerifySerializer, PasswordResetSerializer

User = get_user_model()

# ✅ Signup with OTP
@api_view(["POST"])
@permission_classes([AllowAny])
def signup(request):
    serializer = UserSignupSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        otp_code = user.generate_otp()
        return Response({"message": "User created. OTP sent to email.", "otp": otp_code})
    return Response(serializer.errors, status=400)

# ✅ Login request (password check, then OTP sent)
@api_view(["POST"])
@permission_classes([AllowAny])
def login_request(request):
    email = request.data.get("email")
    password = request.data.get("password")
    user = authenticate(request, email=email, password=password)
    if user is None:
        return Response({"error": "Invalid credentials"}, status=400)
    otp_code = user.generate_otp()
    return Response({"message": "OTP sent to email", "otp": otp_code})

# ✅ Verify OTP -> Issue JWT tokens
@api_view(["POST"])
@permission_classes([AllowAny])
def verify_otp(request):
    serializer = OTPVerifySerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        try:
            user = User.objects.get(email=email)
            if user.otp != otp:
                return Response({"error": "Invalid OTP"}, status=400)

            if user.otp_created_at and timezone.now() - user.otp_created_at > timedelta(minutes=5):
                return Response({"error": "OTP expired"}, status=400)

            user.otp = None
            user.save()

            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Login successful",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            })
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)
    return Response(serializer.errors, status=400)

# ✅ Resend OTP (1-minute cooldown)
@api_view(["POST"])
@permission_classes([AllowAny])
def resend_otp(request):
    email = request.data.get("email")
    try:
        user = User.objects.get(email=email)
        if user.otp_created_at and timezone.now() - user.otp_created_at < timedelta(minutes=1):
            return Response({"error": "Wait 1 minute before requesting new OTP"}, status=400)
        otp_code = user.generate_otp()
        return Response({"message": "New OTP sent", "otp": otp_code})
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

# ✅ Password reset
@api_view(["POST"])
@permission_classes([AllowAny])
def reset_password(request):
    serializer = PasswordResetSerializer(data=request.data)
    if serializer.is_valid():
        try:
            user = User.objects.get(email=serializer.validated_data["email"])
            user.set_password(serializer.validated_data["new_password"])
            user.save()
            return Response({"message": "Password reset successful"})
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)
    return Response(serializer.errors, status=400)

# ✅ Protected profile API
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def profile(request):
    return Response({"id": request.user.id, "email": request.user.email, "name": request.user.name, "role": request.user.role})
