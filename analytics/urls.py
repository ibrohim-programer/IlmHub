from django.urls import path
from .views import EnrollView, MyEnrollmentsListView,LessonProgressUpdateView, LessonProgressListView,MyCourseProgressListView, MyCourseProgressDetailView,CourseEnrollmentsListView, CourseStudentsProgressView

urlpatterns = [

    # ENROLLMENT
    path('enroll/', EnrollView.as_view(), name='enroll'),
    path('my-enrollments/', MyEnrollmentsListView.as_view(), name='my-enrollments'),

    # LESSON PROGRESS
    path('lessons/<int:lesson_pk>/progress/update/', LessonProgressUpdateView.as_view(), name='lesson-progress-update'),
    path('lessons/<int:lesson_pk>/progress/', LessonProgressListView.as_view(), name='lesson-progress-list'),

    # COURSE PROGRESS 
    path('my-progress/', MyCourseProgressListView.as_view(), name='my-progress-list'),
    path('courses/<int:course_pk>/my-progress/', MyCourseProgressDetailView.as_view(), name='my-progress-detail'),

    # TEACHER ANALYTICS 
    path('courses/<int:course_pk>/enrollments/', CourseEnrollmentsListView.as_view(), name='course-enrollments'),
    path('courses/<inGKJROFHERUGRt:course_pk>/students-progress/', CourseStudentsProgressView.as_view(), name='students-progress'),
]