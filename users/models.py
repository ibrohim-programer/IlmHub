from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    
    class Role(models.TextChoices):
        STUDENT = "student",'Talaba'
        TEACHER = 'teacher' ,"O'qituvchi"
        ADMIN = 'admin' , 'Admin'
        
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=200 , unique=True)
    role = models.CharField(max_length=10 , choices=Role.choices , default=Role.STUDENT)
    avatar = models.URLField(null=True , blank=True)
    bio = models.TextField(max_length=100 , blank=True)
    phone = models.CharField(max_length=20 , blank=True)
    cereat_at = models.DateTimeField(auto_now_add=True)
    
    def save(self , *arg , **kwargs ):
        if self.username:
            self.username = self.username.capitalize()
        super().save(*arg , **kwargs) 
    
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
      
   
    @property
    def is_student(self):
        return self.role == self.Role.STUDENT
    
    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER
    
    def __str__(self):
        return self.username
    
    class Meta:
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'
     