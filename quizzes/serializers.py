from rest_framework import serializers
from django.db import transaction
from .models import Quiz, Question, Option


# Serializer for individual options.
class OptionSerializer(serializers.ModelSerializer):

    # Require the user to specify whether an option is correct.
    is_correct = serializers.BooleanField(required=True)

    class Meta:
        model = Option

        fields = [
            "id",
            "text",
            "order",
            "is_correct",
            "feedback"
        ]

        # The database generates the ID automatically.
        read_only_fields = ["id"]


# Serializer for individual questions.
class QuestionSerializer(serializers.ModelSerializer):

    # A question contains multiple options.
    # Enforce a minimum of 2 and a maximum of 10 options.
    options = OptionSerializer(
        many=True,
        min_length=2,
        max_length=10
    )

    class Meta:
        model = Question

        fields = [
            "id",
            "text",
            "order",
            "answer_type",
            "options"
        ]

        read_only_fields = ["id"]

    # Validate the relationship between answer type
    # and the number of correct options.
    def validate(self, attrs):

        options = attrs["options"]
        answer_type = attrs["answer_type"]

        correct_count = 0

        # Count the number of correct options.
        for option in options:
            if option["is_correct"]:
                correct_count += 1

        wrong_count = len(options) - correct_count

        # Single-answer questions must have
        # exactly one correct option.
        if answer_type == Question.AnswerType.SINGLE:

            if correct_count != 1:
                raise serializers.ValidationError({
                    "options": "Single-answer questions must have exactly one correct option."
                })

        # Multiple-answer questions must have
        # at least one correct and one incorrect option.
        elif answer_type == Question.AnswerType.MULTIPLE:

            if correct_count < 1 or wrong_count < 1:
                raise serializers.ValidationError({
                    "options": "Multiple-answer questions must have at least one correct and one wrong option."
                })

        return attrs


# Serializer for the entire quiz.
class QuizSerializer(serializers.ModelSerializer):

    # A quiz must contain between 1 and 50 questions.
    questions = QuestionSerializer(
        many=True,
        min_length=1,
        max_length=50
    )

    # The pass mark is optional.
    # If provided, its minimum value is 1.
    pass_mark = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1
    )

    class Meta:
        model = Quiz

        fields = [
            "id",
            "title",
            "pass_mark",
            "questions"
        ]

        read_only_fields = ["id"]

    # Validate the pass mark against the number of questions.
    def validate(self, attrs):

        questions = attrs["questions"]
        pass_mark = attrs.get("pass_mark")

        question_count = len(questions)

        if pass_mark is not None:

            if pass_mark > question_count:
                raise serializers.ValidationError({
                    "pass_mark": "Pass mark cannot exceed the number of questions."
                })

        return attrs

    # Atomic transaction ensures that either everything
    # is saved successfully or nothing is saved.
    @transaction.atomic
    def create(self, validated_data):

        # Extract the nested question data.
        questions_data = validated_data.pop("questions")

        # Create the quiz using the remaining data.
        quiz = Quiz.objects.create(**validated_data)

        # Create each question belonging to the quiz.
        for question_data in questions_data:

            options_data = question_data.pop("options")

            question = Question.objects.create(
                quiz=quiz,
                **question_data
            )

            # Create each option belonging to the question.
            for option_data in options_data:

                Option.objects.create(
                    question=question,
                    **option_data
                )

        return quiz