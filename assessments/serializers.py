from rest_framework import serializers
from django.utils import timezone
from .models import Quiz, Question, Choice, QuizAttempt, Answer

#   CHOICE
class ChoiceForStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'text']


class ChoiceForTeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'text', 'is_correct']


class ChoiceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'text', 'is_correct']


#   QUESTION
class QuestionForStudentSerializer(serializers.ModelSerializer):
    choices = ChoiceForStudentSerializer(many=True, read_only=True)
    class Meta:
        model = Question
        fields = ['id', 'text', 'choices']


class QuestionForTeacherSerializer(serializers.ModelSerializer):
    choices = ChoiceForTeacherSerializer(many=True, read_only=True)
    class Meta:
        model = Question
        fields = ['id', 'text', 'choices']


class QuestionCreateSerializer(serializers.ModelSerializer):
    choices = ChoiceCreateSerializer(many=True)
    class Meta:
        model = Question
        fields = ['id', 'text', 'choices']
        # quiz → URLdagi quiz_pk dan perform_create da o'rnatiladi
        read_only_fields = ['quiz']
    def validate_choices(self, choices):
        if len(choices) < 2:
            raise serializers.ValidationError("Kamida 2 ta javob varianti bo'lishi kerak.")
        correct_count = sum(1 for c in choices if c.get('is_correct'))
        if correct_count == 0:
            raise serializers.ValidationError("Kamida 1 ta to'g'ri javob belgilanishi kerak.")
        if correct_count > 1:
            raise serializers.ValidationError("Faqat 1 ta to'g'ri javob bo'lishi mumkin.")

        return choices
    def validate(self, attrs):
        quiz = self.context.get('quiz')
        if quiz and hasattr(quiz, 'question'):
            raise serializers.ValidationError("Bu quizda allaqachon savol mavjud.")
        return attrs
    
    def create(self, validated_data):
        choices_data = validated_data.pop('choices')
        question = Question.objects.create(**validated_data)
        Choice.objects.bulk_create([Choice(question=question, **choice)for choice in choices_data])
        return question


#   QUIZ
class QuizForStudentSerializer(serializers.ModelSerializer):
    question = QuestionForStudentSerializer(read_only=True)
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'order', 'question']


class QuizForTeacherSerializer(serializers.ModelSerializer):
    question = QuestionForTeacherSerializer(read_only=True)
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'order', 'question']


class QuizCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'order']
        read_only_fields = ['lesson']


#   QUIZ ATTEMPT
class AttemptAnswerInputSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    choice_id   = serializers.IntegerField()

class QuizAttemptCreateSerializer(serializers.Serializer):
    answers = AttemptAnswerInputSerializer(many=True)
    def validate_answers(self, answers):
        lesson = self.context['lesson']
        questions = Question.objects.filter(quiz__lesson=lesson).prefetch_related('choices')
        question_map = {q.id: q for q in questions}
        if not question_map:
            raise serializers.ValidationError("Bu darsda hali savol yo'q.")
        submitted_ids = [a['question_id'] for a in answers]

        if len(submitted_ids) != len(set(submitted_ids)):
            raise serializers.ValidationError("Bir savolga faqat bitta javob yuboring.")

        if set(submitted_ids) != set(question_map.keys()):
            raise serializers.ValidationError("Barcha savollarga javob bering.")

        for item in answers:
            question = question_map[item['question_id']]
            valid_ids = list(question.choices.values_list('id', flat=True))
            if item['choice_id'] not in valid_ids:
                raise serializers.ValidationError(f"{item['question_id']}-savol uchun noto'g'ri javob varianti.")

        self.context['question_map'] = question_map
        return answers

    def create(self, validated_data):
        answers_data = validated_data['answers']
        lesson = self.context['lesson']
        student = self.context['request'].user
        question_map = self.context['question_map']

        attempt = QuizAttempt.objects.create(student=student,lesson=lesson,total_questions=len(question_map),)
        correct_count  = 0
        answer_objects = []

        for item in answers_data:
            question   = question_map[item['question_id']]
            choice     = question.choices.get(id=item['choice_id'])
            is_correct = choice.is_correct

            if is_correct:
                correct_count += 1

            answer_objects.append(Answer(attempt=attempt,question=question,selected_choice=choice,is_correct=is_correct,))

        Answer.objects.bulk_create(answer_objects)
        score = round((correct_count / len(question_map)) * 100)
        attempt.correct_answers = correct_count
        attempt.score = score
        attempt.is_passed = score >= 60
        attempt.finished_at = timezone.now()
        attempt.save()

        return attempt


class QuizAttemptResultSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.username', read_only=True)
    lesson_title = serializers.CharField(source='lesson.title',    read_only=True)
    class Meta:
        model = QuizAttempt
        fields = ['id', 'student_name', 'lesson_title','total_questions', 'correct_answers', 'score','is_passed', 'started_at', 'finished_at']