from django.urls import path
from .views import (
    QuizListStudentView, QuizListTeacherView, QuizCreateView, QuizDeleteView,
    QuestionCreateView, QuestionDeleteView,
    QuizAttemptView, MyAttemptsListView, LessonAttemptsListView,
)

urlpatterns = [

    # QUIZ 
    path('lessons/<int:lesson_pk>/quizzes/',         QuizListStudentView.as_view(),  name='quiz-list-student'),
    path('lessons/<int:lesson_pk>/quizzes/teacher/', QuizListTeacherView.as_view(),  name='quiz-list-teacher'),
    path('lessons/<int:lesson_pk>/quizzes/create/',  QuizCreateView.as_view(),       name='quiz-create'),
    path('quizzes/<int:quiz_pk>/delete/',             QuizDeleteView.as_view(),       name='quiz-delete'),

    # QUESTION 
    path('quizzes/<int:quiz_pk>/question/create/', QuestionCreateView.as_view(),   name='question-create'),
    path('questions/<int:pk>/delete/',             QuestionDeleteView.as_view(),    name='question-delete'),

    # ATTEMPT
    path('lessons/<int:lesson_pk>/attempt/',    QuizAttemptView.as_view(),       name='quiz-attempt'),
    path('my-attempts/',                        MyAttemptsListView.as_view(),    name='my-attempts'),
    path('lessons/<int:lesson_pk>/attempts/',   LessonAttemptsListView.as_view(), name='lesson-attempts'),
]