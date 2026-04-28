from rest_framework import serializers
from django.contrib.auth import get_user_model
from common.utils import cache_otp , verify_otp
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import authenticate
User = get_user_model()

class RegisterSerializers(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only = True , required = True)
    username = serializers.CharField(write_only = True , required = True)
    class Meta:
        model = User
        fields = ['email' , 'username' ,'role', 'password' , 'password2']
    
    def validate(self, attrs):
            if attrs['password'] != attrs['password2'] :
                raise serializers.ValidationError("Parollar mos emas .")
            return attrs
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        otp = cache_otp(user.email)
        html_message = f"""
                            <html>
                                <body style="font-family: Arial, sans-serif; color: #333;">
                                    <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                                        <h2 style="color: #4CAF50;">Assalomu alaykum!</h2>
                                        <p>Bizning ilovamizdan foydalanayotganingizdan xursandmiz. Hisobingizni tasdiqlash uchun quyidagi koddan foydalaning:</p>
                                        
                                        <div style="background-color: #f4f4f4; padding: 15px; text-align: center; border-radius: 5px; margin: 20px 0;">
                                            <h1 style="letter-spacing: 5px; color: #333; margin: 0;">{otp}</h1>
                                        </div>
                                        
                                        <p style="font-size: 14px; color: #777;"><em>Diqqat: Xavfsizligingiz uchun ushbu kodni hech kimga bermang! Agar siz ro'yxatdan o'tishga harakat qilmagan bo'lsangiz, bu xatni e'tiborsiz qoldiring.</em></p>
                                    </div>
                                </body>
                            </html>
                            """
        
        
        send_mail(
            subject="Ilovamizga xush kelibsiz - Tasdiqlash kodi",
            message=f"Sizning tasdiqlash kodingiz: {otp}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            html_message=html_message, 
            fail_silently=False,)
        return user
       
        
        
class VerifyOTPSerializers(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField()
    
    def validate(self, attrs):
        try:
            email = attrs['email']
            otp = attrs['otp']
            if not verify_otp(email , otp):
                raise serializers.ValidationError("Email yoki otp xato ?")
            return attrs
        except Exception as e:
            raise serializers.ValidationError({"Xatolik yuzaga keldi" : str(e)})
    
    
    
class LoginSerializers(serializers.Serializer):
    email = serializers.EmailField(write_only = True , required = True)
    password = serializers.CharField(write_only = True , required = True) 
    def validate(self, attrs):
        try:
            email = attrs.get('email')
            password = attrs.get('password')
            user = authenticate(request=self.context.get('request'),
                                username = email , password = password
                                )
            if not user:
                raise serializers.ValidationError("Email yoki parol xato!")

            if not user.is_active:
                raise serializers.ValidationError("Akkaunt tasdiqlanmagan!")
            
            attrs['user'] = user        
            return attrs
        except Exception as e:
            raise serializers.ValidationError({"Xatolik yuzaga keldi" : str(e)})

class ProfileSerealizers(serializers.ModelSerializer):
    email = serializers.CharField(read_only = True)
    username = serializers.CharField(read_only = True)
    class Meta:
        model = User
        fields = ["id","email","phone","username","role","avatar","bio",]
        read_only_fields = ['id' , 'email' , 'role' ]
        
class ProfileUpdateSerealizers(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id","email","phone","username","role","avatar","bio",]
        read_only_fields = ['id' , 'email' , 'role' ]



class ForgotPasswordSerealizers(serializers.Serializer):
    email = serializers.EmailField(write_only = True , required = True)
    username = serializers.CharField(write_only = True , required = True)    
    def validate_email(self, value):
        try:
            if not User.objects.filter(email = value).exists():
                raise serializers.ValidationError("Ushbu elektron pochta manziliga ega foydalanuvchi mavjud emas.")
            return value
        except Exception as e:
            raise serializers.ValidationError({"Xatolik yuzaga keldi" : str(e)})
    def create(self, validated_data):
        try:
            email = validated_data['email']
            username = validated_data['username']
            otp = cache_otp(email)
            html_message = f"""
                                <html>
                                    <body style="font-family: Arial, sans-serif; color: #333;">
                                        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                                            <h2 style="color: #4CAF50;">Assalomu alaykum!</h2>
                                            <p>Bizning ilovamizdan foydalanayotganingizdan xursandmiz. Hisobingizni tasdiqlash uchun quyidagi koddan foydalaning:</p>
                                            
                                            <div style="background-color: #f4f4f4; padding: 15px; text-align: center; border-radius: 5px; margin: 20px 0;">
                                                <h1 style="letter-spacing: 5px; color: #333; margin: 0;">{otp}</h1>
                                            </div>
                                            
                                            <p style="font-size: 14px; color: #777;"><em>Diqqat: Xavfsizligingiz uchun ushbu kodni hech kimga bermang! Agar siz ro'yxatdan o'tishga harakat qilmagan bo'lsangiz, bu xatni e'tiborsiz qoldiring.</em></p>
                                        </div>
                                    </body>
                                </html>
                                """
            
            send_mail(
            subject="Ilovamizga xush kelibsiz - Tasdiqlash kodi",
            message=f"Sizning tasdiqlash kodingiz: {otp}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email],
            html_message=html_message, 
            fail_silently=False,)
            
            user = User.objects.get(email=email , username=username)
            return user
            
        except Exception as e:
            raise serializers.ValidationError({"Xatolik yuzaga keldi" : str(e)})
        
        
class VirfiyPasswordSerialezers(serializers.Serializer):
    email = serializers.EmailField(write_only = True , required = True)        
    username = serializers.CharField(write_only = True , required = True)  
    otp = serializers.CharField(write_only = True , required = True)  
    new_password = serializers.CharField(write_only = True , required = True)
    confirm_password = serializers.CharField(write_only = True , required = True)
    
    
    def validate(self, attrs):
        try:
            email = attrs['email']
            otp = attrs['otp']
            
            if not verify_otp(email , otp):
                return serializers.ValidationError("Email yoki otp xato ?")  
            
            if attrs['new_password'] != attrs['confirm_password']:
                raise serializers.ValidationError("Passwords to not match.")
            return attrs
        
        except Exception as e:
            raise serializers.ValidationError({"Xatolik yuzaga keldi" : str(e)})
        
            