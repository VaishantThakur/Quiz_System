from rest_framework import serializers
from django.db import transaction
from .models import Quiz, Question, Option


# Serializer for individual options
class OptionSerializer(serializers.ModelSerializer):
    is_correct = serializers.BooleanField(required=True)

    class Meta:
        model = Option
        fields = ["id", "text", "order", "is_correct", "feedback"]
        read_only_fields = ["id"]


# Serializer for questions and their nested options
class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, min_length=2, max_length=10)

    class Meta:
        model = Question
        fields = ["id", "text", "order", "answer_type", "options"]
        read_only_fields = ["id"]

    def validate(self, attrs):
        options = attrs["options"]
        answer_type = attrs["answer_type"]

        correct_count = 0

        for option in options:
            if option["is_correct"]:
                correct_count += 1

        wrong_count = len(options) - correct_count

        if answer_type == Question.AnswerType.SINGLE:
            if correct_count != 1:
                raise serializers.ValidationError({
                    "options": "Single-answer questions must have exactly one correct option."
                })

        elif answer_type == Question.AnswerType.MULTIPLE:
            if correct_count < 1 or wrong_count < 1:
                raise serializers.ValidationError({
                    "options": "Multiple-answer questions must have at least one correct and one wrong option."
                })

        return attrs


# Serializer for creating and retrieving complete quizzes
class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, min_length=1, max_length=50)

    pass_mark = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1
    )

    class Meta:
        model = Quiz
        fields = ["id", "title", "pass_mark", "questions"]
        read_only_fields = ["id"]

    def validate(self, attrs):
        questions = attrs["questions"]
        pass_mark = attrs.get("pass_mark")

        if pass_mark is not None:
            if pass_mark > len(questions):
                raise serializers.ValidationError({
                    "pass_mark": "Pass mark cannot exceed the number of questions."
                })

        return attrs

    # Atomic ensures that either everything is saved or nothing is saved
    @transaction.atomic
    def create(self, validated_data):
        questions_data = validated_data.pop("questions")

        quiz = Quiz.objects.create(**validated_data)

        for question_data in questions_data:
            options_data = question_data.pop("options")

            question = Question.objects.create(
                quiz=quiz,
                **question_data
            )

            for option_data in options_data:
                Option.objects.create(
                    question=question,
                    **option_data
                )

        return quiz


# Step 3: Learner-facing serializers
# Correct answers and feedback are excluded

class LearnerOptionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Option
        fields = ["id", "text", "order"]


class LearnerQuestionSerializer(serializers.ModelSerializer):
    options = LearnerOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "text", "order", "answer_type", "options"]


class LearnerQuizSerializer(serializers.ModelSerializer):
    questions = LearnerQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "pass_mark", "questions"]


# Step 4: Attempt submission and result serializers

# A regular Serializer is used because the submitted data
# does not directly correspond to a single database model.

class SubmittedAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField(min_value=1)

    # Used for single-answer questions
    option_id = serializers.IntegerField(
        min_value=1,
        required=False
    )

    # Used for multiple-answer questions
    option_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        allow_empty=True
    )

    def validate(self, attrs):
        has_single = "option_id" in attrs
        has_multiple = "option_ids" in attrs

        # Both fields cannot be submitted together
        if has_single and has_multiple:
            raise serializers.ValidationError(
                "Use either option_id or option_ids, not both."
            )

        # At least one of the two fields must be present
        if not has_single and not has_multiple:
            raise serializers.ValidationError(
                "An answer must contain option_id or option_ids."
            )

        return attrs


# Validates the complete attempt submitted by a learner
class AttemptSubmissionSerializer(serializers.Serializer):

    # Username must follow Django's username format
    learner = serializers.RegexField(
        regex=r"^[\w.@+-]+\Z",
        max_length=150
    )

    answers = SubmittedAnswerSerializer(
        many=True,
        min_length=1,
        max_length=50
    )


# Feedback for each option selected by the learner
class PickedOptionFeedbackSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    text = serializers.CharField()
    is_correct = serializers.BooleanField()
    feedback = serializers.CharField()


# Result of an individual question after scoring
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


# Complete result returned after an attempt is submitted
class AttemptResultSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    quiz_id = serializers.IntegerField()
    learner = serializers.CharField()
    score = serializers.IntegerField()
    passed = serializers.BooleanField()
    created_at = serializers.DateTimeField()
    answers = QuestionResultSerializer(many=True)