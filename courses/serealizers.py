from rest_framework import serializers
 
from .models import Course, Module, Lesson
 
 
class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "instructor", "title", "description", "price", "is_published"]
        read_only_fields = ["instructor"]
 
 
class ModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = ["id", "course", "title", "order"]
 
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
 
        request = self.context.get('request')
 
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            self.fields['course'].queryset = Course.objects.filter(
                instructor=request.user
            )
 
 
class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "module", "title", "video_url", "content", "order"]
 
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
 
        request = self.context.get('request')
 
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            self.fields['module'].queryset = Module.objects.filter(
                course__instructor=request.user
            )
 
 
 
 
