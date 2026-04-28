from rest_framework.generics import CreateAPIView, ListAPIView , RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema

from .models import Quiz, Question, QuizAttempt
from .serializers import QuizCreateSerializer, QuizForStudentSerializer,QuestionForTeacherSerializer ,QuizForTeacherSerializer,QuestionCreateSerializer,QuizAttemptCreateSerializer, QuizAttemptResultSerializer
from common.permissions import IsTeacherPermission, IsStudentPermission
from courses.models import Lesson


def get_lesson_or_404(lesson_pk):
    try:
        return Lesson.objects.select_related('module__course').get(pk=lesson_pk)
    except Lesson.DoesNotExist:
        raise NotFound("Dars topilmadi.")


def get_quiz_or_404(quiz_pk):
    try:
        return Quiz.objects.select_related('lesson__module__course').get(pk=quiz_pk)
    except Quiz.DoesNotExist:
        raise NotFound("Quiz topilmadi.")


#   QUIZ
@extend_schema(tags=['Quiz'], summary='Quiz - List (Student)',
               description="URL: /lessons/<lesson_pk>/quizzes/")
class QuizListStudentView(ListAPIView):
    serializer_class = QuizForStudentSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]
    def get_queryset(self):
        lesson = get_lesson_or_404(self.kwargs['lesson_pk'])
        return Quiz.objects.filter(lesson=lesson).prefetch_related('question__choices')


@extend_schema(tags=['Quiz'], summary='Quiz - List (Teacher)',
               description="URL: /lessons/<lesson_pk>/quizzes/teacher/")
class QuizListTeacherView(ListAPIView):
    serializer_class = QuizForTeacherSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_queryset(self):
        lesson = get_lesson_or_404(self.kwargs['lesson_pk'])
        if lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Bu dars sizga tegishli emas.")
        return Quiz.objects.filter(lesson=lesson).prefetch_related('question__choices')


@extend_schema(tags=['Quiz'], summary='Quiz - Create',
               description="URL: /lessons/<lesson_pk>/quizzes/create/")
class QuizCreateView(CreateAPIView):
    serializer_class = QuizCreateSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def perform_create(self, serializer):
        lesson = get_lesson_or_404(self.kwargs['lesson_pk'])
        if lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Siz faqat o'z darslaringizga quiz qo'sha olasiz.")
        serializer.save(lesson=lesson)


@extend_schema(tags=['Quiz'], summary='Quiz - Delete',
               description="URL: /quizzes/<quiz_pk>/delete/")
class QuizDeleteView(RetrieveUpdateDestroyAPIView):
    serializer_class = QuizForTeacherSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_object(self):
        quiz = get_quiz_or_404(self.kwargs['quiz_pk'])
        if quiz.lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Bu quiz sizga tegishli emas.")
        return quiz


#   QUESTION
@extend_schema(tags=['Question'], summary='Question - Create',
               description="URL: /quizzes/<quiz_pk>/question/create/")
class QuestionCreateView(CreateAPIView):
    serializer_class = QuestionCreateSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['quiz'] = get_quiz_or_404(self.kwargs['quiz_pk'])
        return context

    def perform_create(self, serializer):
        quiz = self.get_serializer_context()['quiz']
        if quiz.lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Siz faqat o'z quizlaringizga savol qo'sha olasiz.")
        serializer.save(quiz=quiz)


@extend_schema(tags=['Question'], summary='Question - Delete',
               description="URL: /questions/<pk>/delete/")
class QuestionDeleteView(RetrieveUpdateDestroyAPIView):
    serializer_class = QuestionForTeacherSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_object(self):
        try:
            question = Question.objects.select_related('quiz__lesson__module__course').get(pk=self.kwargs['pk'])
        except Question.DoesNotExist:
            raise NotFound("Savol topilmadi.")
        if question.quiz.lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Bu savol sizga tegishli emas.")
        return question


#   QUIZ ATTEMPT

@extend_schema(tags=['Quiz Attempt'], summary='Testni topshirish',
               description="URL: /lessons/<lesson_pk>/attempt/")
class QuizAttemptView(CreateAPIView):
    serializer_class = QuizAttemptCreateSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['lesson'] = get_lesson_or_404(self.kwargs['lesson_pk'])
        return context

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attempt = serializer.save()
        result = QuizAttemptResultSerializer(attempt)
        return Response(result.data, status=status.HTTP_201_CREATED)


@extend_schema(tags=['Quiz Attempt'], summary='Mening natijalarim')
class MyAttemptsListView(ListAPIView):
    serializer_class = QuizAttemptResultSerializer
    permission_classes = [IsAuthenticated, IsStudentPermission]

    def get_queryset(self):
        return QuizAttempt.objects.filter(student=self.request.user).select_related('student', 'lesson')


@extend_schema(tags=['Quiz Attempt'], summary='Darsning barcha natijalari (Teacher)',
               description="URL: /lessons/<lesson_pk>/attempts/")
class LessonAttemptsListView(ListAPIView):
    serializer_class = QuizAttemptResultSerializer
    permission_classes = [IsAuthenticated, IsTeacherPermission]

    def get_queryset(self):
        lesson = get_lesson_or_404(self.kwargs['lesson_pk'])
        if lesson.module.course.instructor != self.request.user:
            raise PermissionDenied("Bu dars sizga tegishli emas.")
        return QuizAttempt.objects.filter(lesson=lesson).select_related('student', 'lesson')