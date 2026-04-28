from rest_framework.generics import ListAPIView , CreateAPIView , UpdateAPIView , GenericAPIView 
from rest_framework.permissions import IsAuthenticated , AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema
from rest_framework import status

User = get_user_model()


from .serializers import RegisterSerializers ,VerifyOTPSerializers ,LoginSerializers ,ProfileSerealizers ,ProfileUpdateSerealizers,ForgotPasswordSerealizers,VirfiyPasswordSerialezers

@extend_schema(
    tags=["Auth - Register - Login - OTP"],
    summary="Foydalanuvchini ro'yxatdan o'tkazish / Kirish / OTP",
    description="""
    Bu endpoint quyidagi amallarni bajaradi:
    - Yangi foydalanuvchini ro'yxatdan o'tkazish
    
    Role :
     - student
     - teacher
     - admin
    """ 
)
class RegistirView(CreateAPIView):
    serializer_class = RegisterSerializers
    permission_classes = [AllowAny]



@extend_schema(tags=["Auth - Register - Login - OTP"],
               summary="OTP codni tastiqlash.",
               description="""
               Bu endpoint quyidagi amallarni bajaradi:
                - OTP kodni kiriting 
                - OTP code 3 daqiqa amal qiladi.
               """)
class VerifyOTPView(CreateAPIView):
    serializer_class = VerifyOTPSerializers
    permission_classes = [AllowAny]
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data = request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        user = User.objects.get(email = email)
        user.is_active = True
        user.save()
        
        return Response("Akkaunt tasdiqlandi!" , status=200)
    
        
    
@extend_schema(tags=["Auth - Register - Login - OTP"],
               summary="Tizimga kirish",
               description="""
               Bu endpoint quyidagi amallarni bajaradi:
                - Email va Passwordni kiriting.
                - Passwordni unutgan bulasnigiz unutdimni bosing.
               """)
class LoginView(CreateAPIView):
    serializer_class = LoginSerializers
    permission_classes = [AllowAny]
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data = request.data , context = {'request': request})
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        refrish_token = RefreshToken.for_user(user)
        return Response({"User" : user.username , "Role" : user.role , "Access Token" : str(refrish_token.access_token)} , status=200)
    
        
   
@extend_schema(tags=["Profile - Crud"],
               summary="My Profile",
               description="""
               Barcha malumotlarningizni kurung.
               """)

class ProfileView(ListAPIView):
    serializer_class = ProfileSerealizers
    permission_classes = [IsAuthenticated]
    def get(self, request, *args, **kwargs):
        user = self.request.user
        serealizer = ProfileSerealizers(user , data = request.data)
        serealizer.is_valid(raise_exception=True)
        return Response({"User Data" : serealizer.data} , status=200)


@extend_schema(tags=["Profile - Crud"],
               summary="My Profile - Update",
               description="""
               Barcha malumotlarningizni yangilang.
               """)
class ProfileUpdateView(UpdateAPIView):
    serializer_class = ProfileUpdateSerealizers
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        try:
            user = self.request.user
            serializer = ProfileUpdateSerealizers(user , data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(
                {
                    "message": "👤 Profil muvaffaqiyatli yangilandi ✅",
                    "data": serializer.data
                },
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
            
            
@extend_schema(tags=["I forgot my password."],
               summary="Forgot - Password Amal : 1",
               description="""
               Passwordingizni unitdingizmi !
                - Email va Usernameingizni kiriting.
               """)
class ForgotPasswordView(GenericAPIView):
    serializer_class = ForgotPasswordSerealizers
    permission_classes = [AllowAny]
    def post(self , request):
        try:
            serealizers = self.serializer_class(data = request.data)
            serealizers.is_valid(raise_exception=True)
            serealizers.save()
            return Response("Success", status=201)
            
        except Exception as e:
             return Response({"Error" : str(e)} , status=400)
         
        
@extend_schema(tags=["I forgot my password."],
               summary="Verfiy - Password Amal : 2",
               description="""
               Passwordingizni unitdingizmi !
                - Email
                - Username 
                - Otp
                - new_password : Yangi parolingiz
                - confirm_password : Parolingizni takror yozing .
                
                """)
class VerfiyPasswordView(GenericAPIView):
    serializer_class = VirfiyPasswordSerialezers
    permission_classes = [AllowAny]
    def post(self , request) :
        try:
            serealizers = self.serializer_class(data = request.data)
            serealizers.is_valid(raise_exception=True)
            email = serealizers.validated_data['email']
            new_password = serealizers.validated_data['new_password']
            user = User.objects.get(email = email)
            user.set_password(new_password)
            return Response({"Success" : user.password} , status=200)    
            
        except Exception as e:
             return Response({"Error" : str(e)} , status=400)