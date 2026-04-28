from django.db import models
from django.contrib.auth import get_user_model
from courses.models import Lesson
User = get_user_model()


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'course')
        verbose_name = 'Kursga yozilish'
        verbose_name_plural = 'Kursga yozilishlar'
        ordering = ['-enrolled_at']

    def __str__(self):
        return f"{self.student.username} {self.course.title}"


class LessonProgress(models.Model):

    class Status(models.TextChoices):
        NOT_STARTED = 'not_started', 'Boshlanmagan'
        IN_PROGRESS = 'in_progress', 'Jarayonda'
        COMPLETED   = 'completed',   'Tugallangan'

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lesson_progresses')
    lesson = models.ForeignKey('courses.Lesson', on_delete=models.CASCADE, related_name='progresses')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NOT_STARTED)
    watched_seconds = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'lesson')
        verbose_name = 'Dars jarayoni'
        verbose_name_plural = 'Dars jarayonlari'

    def __str__(self):
        return f"{self.student.username} | {self.lesson.title} | {self.status}"


class CourseProgress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='course_progresses')
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE, related_name='progresses')
    total_lessons = models.PositiveIntegerField(default=0)
    completed_lessons = models.PositiveIntegerField(default=0)
    percent = models.PositiveIntegerField(default=0)
    last_activity = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'course')
        verbose_name = 'Kurs jarayoni'
        verbose_name_plural = 'Kurs jarayonlari'

    def __str__(self):
        return f"{self.student.username}  {self.course.title}  {self.percent}%"

    def update_progress(self):
        total = Lesson.objects.filter(module__course=self.course).count()
        completed = LessonProgress.objects.filter(student=self.student,lesson__module__course=self.course,status=LessonProgress.Status.COMPLETED).count()
        self.total_lessons = total
        self.completed_lessons = completed
        self.percent = round((completed / total) * 100) if total > 0 else 0
        self.save()