from rest_framework.generics import CreateAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound, PermissionDenied
from drf_spectacular.utils import extend_schema

from .models import Enrollment, LessonProgress, CourseProgress
from .serializeris import EnrollmentCreateSerializer, EnrollmentSerializer,LessonProgressUpdateSerializer, LessonProgressSerializer,CourseProgressSerializer, CourseProgressDetailSerializer,StudentProgressForTeacherSerializer
from courses.models import Course, Lesson
from common.permissions import IsTeacherPermission, IsStudentPermission


def get_course_or_404(course_pk):
    try:
        return Course.objects.get(pk=course_pk)
    except Course.DoesNotExist:
        raise NotFound("Kurs topilmadi.")


def get_lesson_or_404(lesson_pk):
    try:
        return Lesson.objects.select_related('module__course').get(pk=lesson_pk)
    except Lesson.DoesNotExist:
        raise NotFound("Dars topilmadi.")

#   ENROLLMENT
@extend_schema(tags=['Enrollment'], summary='Kursga yozilish',description="URL: /enroll/  — talaba kursni tanlab yoziladi.")
class EnrollView(CreateAPIView):
    serializer_class = EnrollmentCreateSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]


@extend_schema(tags=['Enrollment'], summary='Mening kurslarim',description="Talabaning yozilgan barcha kurslari.")
class MyEnrollmentsListView(ListAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]

    def get_queryset(self):
        return Enrollment.objects.filter(student=self.request.user,is_active=True,).select_related('course')

#   LESSON PROGRESS
@extend_schema(tags=['Progress'], summary='Dars holatini yangilash',description="URL: /lessons/<lesson_pk>/progress/update/")
class LessonProgressUpdateView(UpdateAPIView):
    serializer_class = LessonProgressUpdateSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]
    http_method_names = ['put', 'patch']

    def get_object(self):
        lesson = get_lesson_or_404(self.kwargs['lesson_pk'])

        if not Enrollment.objects.filter(student=self.request.user,course=lesson.module.course,is_active=True,).exists():
            raise PermissionDenied("Siz bu kursga yozilmagansiz.")

        progress, _ = LessonProgress.objects.get_or_create(student=self.request.user,lesson=lesson,)
        return progress


@extend_schema(tags=['Progress'], summary='Darsning barcha talabalar holati (Teacher)',description="URL: /lessons/<lesson_pk>/progress/")
class LessonProgressListView(ListAPIView):
    serializer_class = LessonProgressSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_queryset(self):
        lesson = get_lesson_or_404(self.kwargs['lesson_pk'])
        if lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Bu dars sizga tegishli emas.")
        return LessonProgress.objects.filter(lesson=lesson).select_related('student', 'lesson')


#   COURSE PROGRESS
@extend_schema(tags=['Progress'], summary='Mening kurs statistikam',description="Talabaning barcha kurslar bo'yicha umumiy foizi.")
class MyCourseProgressListView(ListAPIView):
    serializer_class = CourseProgressSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]

    def get_queryset(self):
        return CourseProgress.objects.filter(student=self.request.user).select_related('course')


@extend_schema(tags=['Progress'], summary='Bitta kurs bo\'yicha batafsil statistika',description="URL: /courses/<course_pk>/my-progress/  — darslar holati bilan.")
class MyCourseProgressDetailView(RetrieveAPIView):
    serializer_class = CourseProgressDetailSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]

    def get_object(self):
        course = get_course_or_404(self.kwargs['course_pk'])

        if not Enrollment.objects.filter(student=self.request.user,course=course,is_active=True,).exists():
            raise PermissionDenied("Siz bu kursga yozilmagansiz.")

        try:
            return CourseProgress.objects.get(student=self.request.user,course=course,)
        except CourseProgress.DoesNotExist:
            raise NotFound("Kurs jarayoni topilmadi.")


#   TEACHER — kurs statistikasi
@extend_schema(tags=['Analytics (Teacher)'], summary='Kursga yozilgan talabalar soni va ro\'yxati',description="URL: /courses/<course_pk>/enrollments/")
class CourseEnrollmentsListView(ListAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_queryset(self):
        course = get_course_or_404(self.kwargs['course_pk'])
        if course.instructor != self.request.user:
            raise PermissionDenied("Bu kurs sizga tegishli emas.")
        return Enrollment.objects.filter(course=course,is_active=True,).select_related('student', 'course')


@extend_schema(tags=['Analytics (Teacher)'], summary='Kurs bo\'yicha talabalar progressi',description="URL: /courses/<course_pk>/students-progress/  — har bir talabaning foizi.")
class CourseStudentsProgressView(ListAPIView):
    serializer_class = StudentProgressForTeacherSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_queryset(self):
        course = get_course_or_404(self.kwargs['course_pk'])
        if course.instructor != self.request.user:
            raise PermissionDenied("Bu kurs sizga tegishli emas.")
        return CourseProgress.objects.filter(course=course,).select_related('student', 'course').order_by('-percent')