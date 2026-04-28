from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Quiz(models.Model):
    lesson = models.ForeignKey('courses.Lesson',on_delete=models.CASCADE,related_name='quizzes')
    title = models.CharField(max_length=255 )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order}-test , {self.title}"

    class Meta:
        verbose_name = 'Test'
        verbose_name_plural = 'Testlar'
        ordering = ['order'] 

class Question(models.Model):
    quiz = models.OneToOneField(Quiz, on_delete=models.CASCADE, related_name='question')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text[:80]

    class Meta:
        verbose_name = 'Savol'
        verbose_name_plural = 'Savollar'

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        mark = "✅" if self.is_correct else "❌"
        return f"{mark} {self.text[:60]}"

    class Meta:
        verbose_name = 'Javob varianti'
        verbose_name_plural = 'Javob variantlari'
        
class QuizAttempt(models.Model):
    student = models.ForeignKey(User ,on_delete=models.CASCADE, related_name='attempts')
    lesson = models.ForeignKey('courses.Lesson', on_delete=models.CASCADE, related_name='attempts')
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    score = models.PositiveIntegerField(default=0)
    is_passed = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        status = "O'tdi ✅" if self.is_passed else "O'tmadi ❌"
        return f"{self.student.username} | {self.lesson.title} | {self.score}% | {status}"

    class Meta:
        verbose_name = 'Urinish'
        verbose_name_plural = 'Urinishlar'
        ordering = ['-started_at']


class Answer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers',)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='student_answers' )
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE, related_name='selected_by')
    is_correct = models.BooleanField(default=False, verbose_name="To'g'ri javobmi?")

    def __str__(self):
        mark = "✅" if self.is_correct else "❌"
        return f"{mark} {self.attempt.student.username} | {self.question.text[:40]}"

    class Meta:
        verbose_name = 'Talaba javobi'
        verbose_name_plural = 'Talaba javoblari'
        unique_together = ('attempt', 'question')