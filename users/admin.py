from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUser(admin.ModelAdmin):
    list_display  = ("id",'email', 'username', 'role', 'is_active')
    list_filter   = ('role', 'is_active')
    
    fieldsets = UserAdmin.fieldsets + (
        ("IlmHub ma'lumotlar" , {
            'fields' : ('role' , 'avatar', 'bio', 'phone')
        }),
    )