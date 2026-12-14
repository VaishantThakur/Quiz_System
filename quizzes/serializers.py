from rest_framework import serializers
from django.db import transaction
from .models import Quiz, Question, Option

class OptionSerializer(serializers.ModelSerializer):
    is_correct = serializers.BooleanField(required=True)
    class Meta:
        model = Option
        fields = ['id', 'text', 'order', 'is_correct', 'feedback']
        read_only_fields = ['id']

class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, min_length=2, max_length=10)
    class Meta:
        model = Question
        fields = ['id', 'text', 'order', 'answer_type', 'options']
        read_only_fields = ['id']
    def validate(self, attrs):
        # Count correct options before any database writes.
        count = sum(option['is_correct'] for option in attrs['options'])
        if attrs['answer_type'] == Question.AnswerType.SINGLE and count != 1:
            raise serializers.ValidationError({'options': 'Single-answer questions require exactly one correct option.'})
        if attrs['answer_type'] == Question.AnswerType.MULTIPLE and not 0 < count < len(attrs['options']):
            raise serializers.ValidationError({'options': 'Multiple-answer questions require at least one correct and one wrong option.'})
        return attrs

class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, min_length=1, max_length=50)
    pass_mark = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'pass_mark', 'questions']
        read_only_fields = ['id']
    def validate(self, attrs):
        mark = attrs.get('pass_mark')
        if mark is not None and mark > len(attrs['questions']):
            raise serializers.ValidationError({'pass_mark': 'Pass mark cannot exceed question count.'})
        return attrs
    @transaction.atomic
    def create(self, validated_data):
        # pop separates nested data from the fields of the parent model.
        questions = validated_data.pop('questions')
        quiz = Quiz.objects.create(**validated_data)
        for data in questions:
            options = data.pop('options')
            question = Question.objects.create(quiz=quiz, **data)
            for option in options:
                Option.objects.create(question=question, **option)
        return quiz

# Separate read-only serializers omit answer keys and feedback.
class LearnerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id', 'text', 'order']

class LearnerQuestionSerializer(serializers.ModelSerializer):
    options = LearnerOptionSerializer(many=True, read_only=True)
    class Meta:
        model = Question
        fields = ['id', 'text', 'order', 'answer_type', 'options']

class LearnerQuizSerializer(serializers.ModelSerializer):
    questions = LearnerQuestionSerializer(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = ['id', 'title', 'pass_mark', 'questions']



# Step 4: Attempt submission serializers
class SubmittedAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField(min_value=1)

    option_id = serializers.IntegerField(
        min_value=1,
        required=False
    )

    option_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        allow_empty=True
    )

    def validate(self, attrs):
        has_single = "option_id" in attrs
        has_multiple = "option_ids" in attrs

        if has_single and has_multiple:
            raise serializers.ValidationError(
                "Use either option_id or option_ids, not both."
            )

        if not has_single and not has_multiple:
            raise serializers.ValidationError(
                "An answer must contain option_id or option_ids."
            )

        return attrs


class AttemptSubmissionSerializer(serializers.Serializer):
    learner = serializers.RegexField(
        regex=r"^[\w.@+-]+\Z",
        max_length=150
    )

    answers = SubmittedAnswerSerializer(
        many=True,
        min_length=1,
        max_length=50
    )


class PickedOptionFeedbackSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    text = serializers.CharField()
    is_correct = serializers.BooleanField()
    feedback = serializers.CharField()


class QuestionResultSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    text = serializers.CharField()
    is_correct = serializers.BooleanField()

    picked_option_ids = serializers.ListField(
        child=serializers.IntegerField()
    )

    correct_option_ids = serializers.ListField(
        child=serializers.IntegerField()
    )

    picked_options = PickedOptionFeedbackSerializer(many=True)


class AttemptResultSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    quiz_id = serializers.IntegerField()
    learner = serializers.CharField()
    score = serializers.IntegerField()
    passed = serializers.BooleanField()
    created_at = serializers.DateTimeField()
    answers = QuestionResultSerializer(many=True)



# Step 5: Attempt history serializers
class AttemptHistoryItemSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    score = serializers.IntegerField()
    passed = serializers.BooleanField()
    created_at = serializers.DateTimeField()


class AttemptHistorySerializer(serializers.Serializer):
    quiz_id = serializers.IntegerField()
    learner = serializers.CharField()
    total_attempts = serializers.IntegerField()
    best_score = serializers.IntegerField(allow_null=True)
    passed = serializers.BooleanField()
    attempts = AttemptHistoryItemSerializer(many=True)

