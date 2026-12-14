from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.exceptions import ValidationError
from .models import Attempt, AttemptAnswer, Question


# Handles validation, scoring and saving of an attempt.
# Keeping this logic here prevents views.py from becoming too complicated.

@transaction.atomic
def submit_attempt(quiz, validated_data):

    learner_name = validated_data["learner"]
    submitted_answers = validated_data["answers"]

    # Retrieve all questions and their associated options
    questions = list(
        quiz.questions.prefetch_related("options").all()
    )

    # Dictionary comprehension for accessing questions by ID
    questions_by_id = {
        question.id: question for question in questions
    }

    expected_question_ids = set(questions_by_id.keys())

    submitted_question_ids = [
        answer["question_id"] for answer in submitted_answers
    ]

    # A set removes duplicates, allowing us to detect repeated questions
    if len(submitted_question_ids) != len(set(submitted_question_ids)):
        raise ValidationError({
            "answers": "Duplicate questions are not allowed."
        })

    # Every question must be answered exactly once
    if set(submitted_question_ids) != expected_question_ids:
        raise ValidationError({
            "answers": "Submit exactly one answer for every question belonging to this quiz."
        })

    score = 0
    prepared_answers = []
    question_results = []

    for answer in submitted_answers:

        question_id = answer["question_id"]
        question = questions_by_id[question_id]

        # Single-answer questions require option_id
        if question.answer_type == Question.AnswerType.SINGLE:

            if "option_id" not in answer:
                raise ValidationError({
                    "answers": f"Question {question_id} requires option_id."
                })

            picked_ids = [answer["option_id"]]

        # Multiple-answer questions require option_ids
        elif question.answer_type == Question.AnswerType.MULTIPLE:

            if "option_ids" not in answer:
                raise ValidationError({
                    "answers": f"Question {question_id} requires option_ids."
                })

            picked_ids = answer["option_ids"]

        else:
            raise ValidationError({
                "answers": "Unsupported answer type."
            })

        picked_set = set(picked_ids)

        # Reject repeated option IDs
        if len(picked_ids) != len(picked_set):
            raise ValidationError({
                "answers": f"Question {question_id} contains duplicate option IDs."
            })

        options_by_id = {
            option.id: option
            for option in question.options.all()
        }

        valid_option_ids = set(options_by_id.keys())

        # issubset checks whether every selected option
        # belongs to the current question
        if not picked_set.issubset(valid_option_ids):
            raise ValidationError({
                "answers": f"An option selected for question {question_id} does not belong to that question."
            })

        # Collect all correct option IDs
        correct_option_ids = {
            option.id
            for option in options_by_id.values()
            if option.is_correct
        }

        # Set equality means every correct option must be selected
        # and no incorrect options can be included.
        # The order in which options are selected does not matter.

        is_correct = picked_set == correct_option_ids

        if is_correct:
            score += 1

        picked_options = [
            options_by_id[option_id]
            for option_id in picked_ids
        ]

        # Store validated answers temporarily before saving
        prepared_answers.append({
            "question": question,
            "picked_options": picked_options
        })

        picked_feedback = []

        # Collect feedback for every selected option
        for option in picked_options:

            picked_feedback.append({
                "id": option.id,
                "text": option.text,
                "is_correct": option.is_correct,
                "feedback": option.feedback
            })

        # Prepare the result for this question
        question_results.append({
            "question_id": question.id,
            "text": question.text,
            "is_correct": is_correct,
            "picked_option_ids": picked_ids,
            "correct_option_ids": sorted(correct_option_ids),
            "picked_options": picked_feedback
        })

    # Determine whether the learner passed
    # If no pass mark is specified, every attempt passes

    if quiz.pass_mark is None:
        passed = True

    else:
        passed = score >= quiz.pass_mark

    # Retrieve Django's user model
    User = get_user_model()

    # Retrieve an existing learner or create a new one
    learner, created = User.objects.get_or_create(
        username=learner_name
    )

    # Newly created learner records are not login accounts
    if created:
        learner.set_unusable_password()
        learner.save(update_fields=["password"])

    # Save the attempt only after all answers have been validated
    attempt = Attempt.objects.create(
        quiz=quiz,
        learner=learner,
        score=score,
        passed=passed
    )

    # Save each individual answer
    for prepared_answer in prepared_answers:

        attempt_answer = AttemptAnswer.objects.create(
            attempt=attempt,
            question=prepared_answer["question"]
        )

        # set() establishes the many-to-many relationship
        # between an attempt answer and its selected options
        attempt_answer.picked_options.set(
            prepared_answer["picked_options"]
        )

    # Return the complete attempt result
    return {
        "id": attempt.id,
        "quiz_id": quiz.id,
        "learner": learner.username,
        "score": score,
        "passed": passed,
        "created_at": attempt.created_at,
        "answers": question_results
    }