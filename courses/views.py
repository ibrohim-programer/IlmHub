from rest_framework.generics import ListAPIView, CreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied, NotFound
from drf_spectacular.utils import extend_schema
from django.contrib.auth import get_user_model
 
from .serealizers import CourseSerializer, ModuleSerializer, LessonSerializer
from .models import Course, Module, Lesson
from common.permissions import IsTeacherPermission
 
User = get_user_model()
 
'''Course'''
 
@extend_schema(
    tags=['Course'],
    summary='Course - List',
    description="""
    - Nashr etilgan barcha kurslar ro'yxati.""")
class CourseListView(ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
 
    def get_queryset(self):
        return Course.objects.filter(is_published=True)
 
@extend_schema(
    tags=['Course'],
    summary='Course - Create',
    description="""
    - O'qituvchilar kurs yarata oladi.""",
)
class CourseCreateView(CreateAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]
 
    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)
 
@extend_schema(
    tags=['Course'],
    summary='Course - Update / Delete',
    description="""
    - Faqat kurs egasi o'zgartira yoki o'chira oladi.""",
)
class CourseRetrieveUpdateDeleteView(RetrieveUpdateDestroyAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]
    http_method_names = ['get', 'put', 'delete']
 
    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)
 
 
''' Module '''
 
@extend_schema(
    tags=['Module'],
    summary='Module - List',
    description="""
    - Nashr etilgan kurslarga tegishli modullar ro'yxati.""",
)
class ModuleListView(ListAPIView):
    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated]
 
    def get_queryset(self):
        course_pk = self.kwargs['course_pk']
        if not Course.objects.filter(pk=course_pk, is_published=True).exists():
            raise NotFound("Kurs topilmadi yoki nashr etilmagan.")
        return Module.objects.filter(course_id=course_pk)
 
 
@extend_schema(
    tags=['Module'],
    summary='Module - Create',
    description="""
    - O'qituvchilar faqat o'z kurslariga modul qo'sha oladi.""",
)
class ModuleCreateView(CreateAPIView):
    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]
 
    def perform_create(self, serializer):
        course_pk = self.kwargs['course_pk']
        try:
            course = Course.objects.get(pk=course_pk)
        except Course.DoesNotExist:
            raise NotFound("Kurs topilmadi.")
 
        if course.instructor != self.request.user:
            raise PermissionDenied("Siz faqat o'z kurslaringizga modul qo'sha olasiz.")
 
        serializer.save(course=course)
 
 
@extend_schema(
    tags=['Module'],
    summary='Module - Retrieve / Update / Delete',
    description="""
    - Faqat modul egasi (kurs instructor) o'zgartira yoki o'chira oladi.""",
)
class ModuleRetrieveUpdateDeleteView(RetrieveUpdateDestroyAPIView):
    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]
    http_method_names = ['get', 'put', 'delete']
 
    def get_queryset(self):
        return Module.objects.filter(course__instructor=self.request.user)
 
'''Lesson'''
 
@extend_schema(
    tags=['Lesson'],
    summary='Lesson - List',
    description="""
    - Nashr etilgan kurslarga tegishli darslar ro'yxati.""",
)
class LessonListView(ListAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]
 
    def get_queryset(self):
        module_pk = self.kwargs['module_pk']
        if not Module.objects.filter(pk=module_pk, course__is_published=True).exists():
            raise NotFound("Modul topilmadi yoki kurs nashr etilmagan.")
        return Lesson.objects.filter(module_id=module_pk)
 
 
@extend_schema(
    tags=['Lesson'],
    summary='Lesson - Create',
    description="""
    - O'qituvchilar faqat o'z kurslarining modullariga dars qo'sha oladi.""",
)
class LessonCreateView(CreateAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]
 
    def perform_create(self, serializer):
        module_pk = self.kwargs['module_pk']
        try:
            module = Module.objects.select_related('course').get(pk=module_pk)
        except Module.DoesNotExist:
            raise NotFound("Modul topilmadi.")
 
        if module.course.instructor != self.request.user:
            raise PermissionDenied("Siz faqat o'z kurslaringizning modullariga dars qo'sha olasiz.")
 
        serializer.save(module=module)
 
 
@extend_schema(
    tags=['Lesson'],
    summary='Lesson - Update / Delete',
    description="""
    - Faqat dars egasi (kurs instructor) o'zgartira yoki o'chira oladi.""",
)
class LessonRetrieveUpdateDeleteView(RetrieveUpdateDestroyAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]
    http_method_names = ['get', 'put', 'delete']
 
    def get_queryset(self):
        return Lesson.objects.filter(module__course__instructor=self.request.user)
 