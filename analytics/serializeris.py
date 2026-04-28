from rest_framework import serializers
from .models import Enrollment, LessonProgress, CourseProgress
from django.utils import timezone


# ENROLLMENT
class EnrollmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'enrolled_at']
        read_only_fields = ['enrolled_at']

    def validate_course(self, course):
        if not course.is_published:
            raise serializers.ValidationError("Bu kurs hali nashr etilmagan.")
        return course

    def validate(self, attrs):
        student = self.context['request'].user
        course = attrs['course']
        if Enrollment.objects.filter(student=student, course=course).exists():
            raise serializers.ValidationError("Siz bu kursga allaqachon yozilgansiz.")
        return attrs

    def create(self, validated_data):
        student = self.context['request'].user
        course = validated_data['course']
        enrollment = Enrollment.objects.create(student=student, course=course)
        CourseProgress.objects.create(student=student,course=course,total_lessons=course.module_set.values('lesson').count())
        return enrollment


class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source='course.title', read_only=True)
    course_id    = serializers.IntegerField(source='course.id', read_only=True)
    class Meta:
        model = Enrollment
        fields = ['id', 'course_id', 'course_title', 'enrolled_at', 'is_active']


#   LESSON PROGRESS
class LessonProgressUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = ['id', 'lesson', 'status', 'watched_seconds']
        read_only_fields = ['lesson']

    def validate_watched_seconds(self, value):
        if value < 0:
            raise serializers.ValidationError("watched_seconds manfiy bo'lishi mumkin emas.")
        return value

    def validate_status(self, value):
        instance = self.instance
        if instance and instance.status == LessonProgress.Status.COMPLETED:
            raise serializers.ValidationError("Tugallangan darsni qayta o'zgartirish mumkin emas.")
        return value

    def update(self, instance, validated_data):
        instance.watched_seconds = validated_data.get('watched_seconds', instance.watched_seconds)
        new_status = validated_data.get('status', instance.status)
        if new_status == LessonProgress.Status.COMPLETED and instance.status != LessonProgress.Status.COMPLETED:
            instance.completed_at = timezone.now()
        instance.status = new_status
        instance.save()

        CourseProgress.objects.filter(student=instance.student,course=instance.lesson.module.course).first().update_progress()
        return instance


class LessonProgressSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)

    class Meta:
        model = LessonProgress
        fields = ['id', 'lesson', 'lesson_title', 'status', 'watched_seconds', 'completed_at']

#   COURSE PROGRESS
class CourseProgressSerializer(serializers.ModelSerializer):
    course_title   = serializers.CharField(source='course.title', read_only=True)
    student_name   = serializers.CharField(source='student.username', read_only=True)

    class Meta:
        model = CourseProgress
        fields = ['id', 'course_title', 'student_name','total_lessons', 'completed_lessons','percent', 'last_activity',]


class CourseProgressDetailSerializer(serializers.ModelSerializer):
    course_title    = serializers.CharField(source='course.title', read_only=True)
    lesson_progresses = serializers.SerializerMethodField()

    class Meta:
        model = CourseProgress
        fields = ['id', 'course_title','total_lessons', 'completed_lessons','percent', 'last_activity','lesson_progresses']

    def get_lesson_progresses(self, obj):
        progresses = LessonProgress.objects.filter(student=obj.student,lesson__module__course=obj.course,).select_related('lesson').order_by('lesson__module__order', 'lesson__order')
        return LessonProgressSerializer(progresses, many=True).data

class StudentProgressForTeacherSerializer(serializers.ModelSerializer):
    student_name  = serializers.CharField(source='student.username', read_only=True)
    student_email = serializers.CharField(source='student.email',    read_only=True)

    class Meta:
        model = CourseProgress
        fields = ['student_name', 'student_email','total_lessons', 'completed_lessons','percent', 'last_activity']