from django.urls import path
from .views import (CourseListView, CourseCreateView, CourseRetrieveUpdateDeleteView,
    ModuleListView, ModuleCreateView, ModuleRetrieveUpdateDeleteView,
    LessonListView, LessonCreateView, LessonRetrieveUpdateDeleteView,
)
 
urlpatterns = [
    # Course
    path('courses/',CourseListView.as_view(),name='course-list'),
    path('courses/create/',CourseCreateView.as_view(),name='course-create'),
    path('courses/<int:pk>/',CourseRetrieveUpdateDeleteView.as_view(), name='course-detail'),
    
    # Module
    path('courses/<int:course_pk>/modules/',ModuleListView.as_view(),name='module-list'),
    path('courses/<int:course_pk>/modules/create/',ModuleCreateView.as_view(),name='module-create'),
    path('modules/<int:pk>/',ModuleRetrieveUpdateDeleteView.as_view(), name='module-detail'),
 
    # Lesson
    path('modules/<int:module_pk>/lessons/',LessonListView.as_view(),name='lesson-list'),
    path('modules/<int:module_pk>/lessons/create/',LessonCreateView.as_view(), name='lesson-create'),
    path('lessons/<int:pk>/',LessonRetrieveUpdateDeleteView.as_view(),  name='lesson-detail'),
]
 