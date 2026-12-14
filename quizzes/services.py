from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Attempt, AttemptAnswer, Question


@transaction.atomic
def submit_attempt(quiz, validated_data):

    learner_name = validated_data["learner"]
    submitted_answers = validated_data["answers"]

    questions = list(
        quiz.questions.prefetch_related("options").all()
    )

    # Map question IDs to their corresponding objects.
    questions_by_id = {
        question.id: question for question in questions
    }

    expected_question_ids = set(questions_by_id.keys())

    submitted_question_ids = [
        answer["question_id"] for answer in submitted_answers
    ]

    # Reject duplicate questions.
    if len(submitted_question_ids) != len(set(submitted_question_ids)):
        raise ValidationError({
            "answers": "Duplicate questions are not allowed."
        })

    # Every question must be answered exactly once.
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

        # Validate the submitted field against the answer type.
        if question.answer_type == Question.AnswerType.SINGLE:

            if "option_id" not in answer:
                raise ValidationError({
                    "answers": f"Question {question_id} requires option_id."
                })

            picked_ids = [answer["option_id"]]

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

        # Reject repeated option IDs.
        if len(picked_ids) != len(picked_set):
            raise ValidationError({
                "answers": f"Question {question_id} contains duplicate option IDs."
            })

        options_by_id = {
            option.id: option
            for option in question.options.all()
        }

        valid_option_ids = set(options_by_id.keys())

        # Check that every selected option belongs to this question.
        if not picked_set.issubset(valid_option_ids):
            raise ValidationError({
                "answers": f"An option selected for question {question_id} does not belong to that question."
            })

        correct_option_ids = {
            option.id
            for option in options_by_id.values()
            if option.is_correct
        }

        # Set equality ensures that all correct options and
        # no incorrect options have been selected.
        is_correct = picked_set == correct_option_ids

        if is_correct:
            score += 1

        picked_options = [
            options_by_id[option_id]
            for option_id in picked_ids
        ]

        prepared_answers.append({
            "question": question,
            "picked_options": picked_options
        })

        picked_feedback = []

        for option in picked_options:
            picked_feedback.append({
                "id": option.id,
                "text": option.text,
                "is_correct": option.is_correct,
                "feedback": option.feedback
            })

        question_results.append({
            "question_id": question.id,
            "text": question.text,
            "is_correct": is_correct,
            "picked_option_ids": picked_ids,
            "correct_option_ids": sorted(correct_option_ids),
            "picked_options": picked_feedback
        })

    # A quiz without a pass mark automatically passes.
    if quiz.pass_mark is None:
        passed = True
    else:
        passed = score >= quiz.pass_mark

    # Retrieve or create the learner after validation.
    User = get_user_model()

    learner, created = User.objects.get_or_create(
        username=learner_name
    )

    if created:
        learner.set_unusable_password()
        learner.save(update_fields=["password"])

    # Save the attempt only after all answers are validated.
    attempt = Attempt.objects.create(
        quiz=quiz,
        learner=learner,
        score=score,
        passed=passed
    )

    for prepared_answer in prepared_answers:

        attempt_answer = AttemptAnswer.objects.create(
            attempt=attempt,
            question=prepared_answer["question"]
        )

        attempt_answer.picked_options.set(
            prepared_answer["picked_options"]
        )

    return {
        "id": attempt.id,
        "quiz_id": quiz.id,
        "learner": learner.username,
        "score": score,
        "passed": passed,
        "created_at": attempt.created_at,
        "answers": question_results
    }


# Step 5: Retrieve learner attempt history
from django.db.models import Max


def get_attempt_history(quiz, learner_name):

    # Retrieve attempts belonging to this quiz and learner.
    attempts = Attempt.objects.filter(
        quiz=quiz,
        learner__username=learner_name
    ).order_by("-created_at", "-id")

    # Find the highest score across all attempts.
    best_score = attempts.aggregate(
        best_score=Max("score")
    )["best_score"]

    # Once a learner passes, their overall status remains passed.
    overall_passed = attempts.filter(passed=True).exists()

    attempt_history = []

    for attempt in attempts:
        attempt_history.append({
            "id": attempt.id,
            "score": attempt.score,
            "passed": attempt.passed,
            "created_at": attempt.created_at
        })

    return {
        "quiz_id": quiz.id,
        "learner": learner_name,
        "total_attempts": len(attempt_history),
        "best_score": best_score,
        "passed": overall_passed,
        "attempts": attempt_history
    }

