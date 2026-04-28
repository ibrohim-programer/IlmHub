from django.contrib import admin

from .models import Course , Module , Lesson


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['id',"instructor","title","description","price","is_published","created_at"]
    
    
@admin.register(Module)
class ModeleAdmin(admin.ModelAdmin):
    list_display = ['id','course','title','order','created_at']
    
    
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ["id","module","title","video_url","content","order",'created_at']