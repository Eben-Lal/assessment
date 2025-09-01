from django.urls import path
from .views import signup, login_request, verify_otp, resend_otp, reset_password, profile

urlpatterns = [
    path("signup/", signup),
    path("login/", login_request),
    path("verify-otp/", verify_otp),
    path("resend-otp/", resend_otp),
    path("reset-password/", reset_password),
    path("profile/", profile),
]
