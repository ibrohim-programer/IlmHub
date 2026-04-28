from django.urls import path
from .views import RegistirView , LoginView , VerifyOTPView , ProfileView , ProfileUpdateView , ForgotPasswordView , VerfiyPasswordView


urlpatterns = [
    # AUTH
    path("registir/" , RegistirView.as_view() , name='registir'),
    path("verify-otp/" , VerifyOTPView.as_view() , name='verify-otp'),
    path("login/" , LoginView.as_view() , name='login'),

    # Profile
    path("profile/" , ProfileView.as_view() , name='profile-list'),
    path("profile-update/" , ProfileUpdateView.as_view() , name='profile-update'),
    
    # Forgot Password
    path("forgot-password" , ForgotPasswordView.as_view() , name='forgot-password'),
    path("verfiy-password" , VerfiyPasswordView.as_view() , name='verfiy-password'),
]