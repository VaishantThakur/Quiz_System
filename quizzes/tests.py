from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from unittest.mock import patch
from .models import Quiz, Question, Option


class QuizAPITests(APITestCase):

    # setUp runs before every individual test.
    # Each test receives a fresh sample payload.
    def setUp(self):

        self.url = reverse("quiz-create")

        self.payload = {
            "title": "Physics Quiz",
            "pass_mark": 1,
            "questions": [
                {
                    "text": "What is the SI unit of force?",
                    "order": 1,
                    "answer_type": "single",
                    "options": [
                        {
                            "text": "Newton",
                            "order": 1,
                            "is_correct": True,
                            "feedback": "Correct."
                        },
                        {
                            "text": "Joule",
                            "order": 2,
                            "is_correct": False,
                            "feedback": "Incorrect."
                        }
                    ]
                },
                {
                    "text": "Which quantities are vectors?",
                    "order": 2,
                    "answer_type": "multiple",
                    "options": [
                        {
                            "text": "Velocity",
                            "order": 1,
                            "is_correct": True,
                            "feedback": "Correct."
                        },
                        {
                            "text": "Force",
                            "order": 2,
                            "is_correct": True,
                            "feedback": "Correct."
                        },
                        {
                            "text": "Mass",
                            "order": 3,
                            "is_correct": False,
                            "feedback": "Incorrect."
                        }
                    ]
                }
            ]
        }

    # Helper function for testing invalid requests.
    # Verify that the request is rejected and nothing is saved.
    def assert_rejected(self):

        response = self.client.post(
            self.url,
            self.payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Quiz.objects.count(), 0)
        self.assertEqual(Question.objects.count(), 0)
        self.assertEqual(Option.objects.count(), 0)

    # Test 1: Create a valid quiz.
    def test_create_valid_quiz(self):

        response = self.client.post(
            self.url,
            self.payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(Quiz.objects.count(), 1)
        self.assertEqual(Question.objects.count(), 2)
        self.assertEqual(Option.objects.count(), 5)

    # Test 2: Retrieve the complete quiz.
    def test_retrieve_quiz(self):

        created = self.client.post(
            self.url,
            self.payload,
            format="json"
        )

        self.assertEqual(
            created.status_code,
            status.HTTP_201_CREATED
        )

        quiz_id = created.data["id"]

        response = self.client.get(
            reverse("quiz-detail", args=[quiz_id])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data, created.data)

    # Test 3: Quiz containing no questions.
    def test_zero_questions(self):

        self.payload["questions"] = []

        self.assert_rejected()

    # Test 4: Quiz containing more than 50 questions.
    def test_too_many_questions(self):

        question = self.payload["questions"][0]

        self.payload["questions"] = [question] * 51

        self.assert_rejected()

    # Test 5: Question containing only one option.
    def test_too_few_options(self):

        self.payload["questions"][0]["options"] = (
            self.payload["questions"][0]["options"][:1]
        )

        self.assert_rejected()

    # Test 6: Question containing more than 10 options.
    def test_too_many_options(self):

        option = self.payload["questions"][0]["options"][0]

        self.payload["questions"][0]["options"] = [option] * 11

        self.assert_rejected()

    # Test 7: Single-answer question with no correct options.
    def test_single_no_correct_answer(self):

        for option in self.payload["questions"][0]["options"]:
            option["is_correct"] = False

        self.assert_rejected()

    # Test 8: Single-answer question with two correct options.
    def test_single_two_correct_answers(self):

        for option in self.payload["questions"][0]["options"]:
            option["is_correct"] = True

        self.assert_rejected()

    # Test 9: Multiple-answer question with no correct options.
    def test_multiple_no_correct_answers(self):

        for option in self.payload["questions"][1]["options"]:
            option["is_correct"] = False

        self.assert_rejected()

    # Test 10: Multiple-answer question with no wrong options.
    def test_multiple_all_correct(self):

        for option in self.payload["questions"][1]["options"]:
            option["is_correct"] = True

        self.assert_rejected()

    # Test 11: Multiple-answer question with one correct option.
    def test_multiple_one_correct(self):

        self.payload["questions"][1]["options"][1]["is_correct"] = False

        response = self.client.post(
            self.url,
            self.payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    # Test 12: Pass mark equal to zero.
    def test_zero_pass_mark(self):

        self.payload["pass_mark"] = 0

        self.assert_rejected()

    # Test 13: Negative pass mark.
    def test_negative_pass_mark(self):

        self.payload["pass_mark"] = -1

        self.assert_rejected()

    # Test 14: Pass mark exceeds the number of questions.
    def test_pass_mark_too_high(self):

        self.payload["pass_mark"] = 3

        self.assert_rejected()

    # Test 15: Pass mark is omitted.
    def test_optional_pass_mark(self):

        del self.payload["pass_mark"]

        response = self.client.post(
            self.url,
            self.payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertIsNone(response.data["pass_mark"])

    # Test 16: Unsupported answer type.
    def test_invalid_answer_type(self):

        self.payload["questions"][0]["answer_type"] = "unknown"

        self.assert_rejected()

    # Test 17: First question is valid but second is invalid.
    # Neither question nor the quiz should be saved.
    def test_invalid_nested_question(self):

        self.payload["questions"][1]["options"] = []

        self.assert_rejected()

    # Test 18: Retrieve a quiz that does not exist.
    def test_nonexistent_quiz(self):

        response = self.client.get(
            reverse("quiz-detail", args=[99999])
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # Test 19: Simulate a failure during database creation.
    # patch temporarily replaces the option creation method.
    # The transaction should undo earlier database writes.
    def test_atomic_transaction_rollback(self):

        with patch(
            "quizzes.serializers.Option.objects.create",
            side_effect=RuntimeError("Simulated database failure")
        ):

            with self.assertRaises(RuntimeError):

                self.client.post(
                    self.url,
                    self.payload,
                    format="json"
                )

        self.assertEqual(Quiz.objects.count(), 0)
        self.assertEqual(Question.objects.count(), 0)
        self.assertEqual(Option.objects.count(), 0)

    # Test 20: Missing correctness field.
    def test_missing_is_correct(self):

        del self.payload["questions"][0]["options"][0]["is_correct"]

        self.assert_rejected()

    # Test 21: Missing feedback.
    def test_missing_feedback(self):

        del self.payload["questions"][0]["options"][0]["feedback"]

        self.assert_rejected()

from django.contrib.auth import get_user_model
from unittest.mock import patch
from rest_framework.test import APITestCase
from .models import Quiz, Question, Option, Attempt, AttemptAnswer


class DayTwoQuizTests(APITestCase):

    def setUp(self):

        self.quiz = Quiz.objects.create(
            title="Physics Quiz",
            pass_mark=2
        )

        self.q1 = Question.objects.create(
            quiz=self.quiz,
            text="What is the SI unit of force?",
            order=1,
            answer_type="single"
        )

        self.q2 = Question.objects.create(
            quiz=self.quiz,
            text="Which quantities are vectors?",
            order=2,
            answer_type="multiple"
        )

        self.o1 = Option.objects.create(
            question=self.q1, text="Newton",
            order=1, is_correct=True,
            feedback="Correct unit of force."
        )

        self.o2 = Option.objects.create(
            question=self.q1, text="Joule",
            order=2, is_correct=False,
            feedback="Joule measures energy."
        )

        self.o3 = Option.objects.create(
            question=self.q2, text="Velocity",
            order=1, is_correct=True,
            feedback="Velocity is a vector."
        )

        self.o4 = Option.objects.create(
            question=self.q2, text="Force",
            order=2, is_correct=True,
            feedback="Force is a vector."
        )

        self.o5 = Option.objects.create(
            question=self.q2, text="Mass",
            order=3, is_correct=False,
            feedback="Mass is a scalar."
        )

        self.take_url = f"/quizzes/{self.quiz.id}/take"
        self.attempt_url = f"/quizzes/{self.quiz.id}/attempts"

        self.payload = {
            "learner": "TestLearner",
            "answers": [
                {
                    "question_id": self.q1.id,
                    "option_id": self.o1.id
                },
                {
                    "question_id": self.q2.id,
                    "option_ids": [self.o3.id, self.o4.id]
                }
            ]
        }

    # Helper for submitting an attempt.
    def submit(self):
        return self.client.post(
            self.attempt_url,
            self.payload,
            format="json"
        )

    # Invalid requests must not create database records.
    def assert_rejected(self):
        response = self.submit()

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Attempt.objects.count(), 0)
        self.assertEqual(AttemptAnswer.objects.count(), 0)

        self.assertFalse(
            get_user_model().objects.filter(
                username="TestLearner"
            ).exists()
        )

    # Step 3: Learner view tests

    def test_learner_view_success(self):
        response = self.client.get(self.take_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["questions"]), 2)

    def test_learner_view_hides_correctness(self):
        response = self.client.get(self.take_url)

        for question in response.data["questions"]:
            for option in question["options"]:
                self.assertNotIn("is_correct", option)

    def test_learner_view_hides_feedback(self):
        response = self.client.get(self.take_url)

        for question in response.data["questions"]:
            for option in question["options"]:
                self.assertNotIn("feedback", option)

    def test_learner_view_missing_quiz(self):
        response = self.client.get("/quizzes/999999/take")
        self.assertEqual(response.status_code, 404)

    # Step 4: Attempt submission and scoring tests

    def test_all_answers_correct(self):
        response = self.submit()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 2)
        self.assertTrue(response.data["passed"])

    def test_wrong_single_answer(self):
        self.payload["answers"][0]["option_id"] = self.o2.id

        response = self.submit()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 1)
        self.assertFalse(response.data["passed"])

    def test_partial_multiple_answer(self):
        self.payload["answers"][1]["option_ids"] = [
            self.o3.id
        ]

        response = self.submit()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 1)

    def test_multiple_answer_with_extra_wrong_option(self):
        self.payload["answers"][1]["option_ids"] = [
            self.o3.id, self.o4.id, self.o5.id
        ]

        response = self.submit()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 1)

    def test_multiple_answer_order_independence(self):
        self.payload["answers"][1]["option_ids"] = [
            self.o4.id, self.o3.id
        ]

        response = self.submit()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 2)

    def test_missing_question(self):
        self.payload["answers"].pop()
        self.assert_rejected()

    def test_duplicate_question(self):
        self.payload["answers"].append(
            self.payload["answers"][0].copy()
        )
        self.assert_rejected()

    def test_unknown_question(self):
        self.payload["answers"][0]["question_id"] = 999999
        self.assert_rejected()

    def test_option_from_another_question(self):
        self.payload["answers"][0]["option_id"] = self.o3.id
        self.assert_rejected()

    def test_unknown_option(self):
        self.payload["answers"][0]["option_id"] = 999999
        self.assert_rejected()

    def test_wrong_field_for_single_answer(self):
        self.payload["answers"][0].pop("option_id")

        self.payload["answers"][0]["option_ids"] = [
            self.o1.id
        ]

        self.assert_rejected()

    def test_wrong_field_for_multiple_answer(self):
        self.payload["answers"][1].pop("option_ids")

        self.payload["answers"][1]["option_id"] = self.o3.id

        self.assert_rejected()

    def test_both_answer_fields(self):
        self.payload["answers"][0]["option_ids"] = [
            self.o1.id
        ]

        self.assert_rejected()

    def test_duplicate_option_ids(self):
        self.payload["answers"][1]["option_ids"] = [
            self.o3.id, self.o3.id, self.o4.id
        ]

        self.assert_rejected()

    def test_quiz_without_pass_mark(self):
        self.quiz.pass_mark = None
        self.quiz.save()

        self.payload["answers"][0]["option_id"] = self.o2.id
        self.payload["answers"][1]["option_ids"] = [self.o5.id]

        response = self.submit()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 0)
        self.assertTrue(response.data["passed"])

    def test_feedback_and_selected_options_saved(self):
        response = self.submit()

        self.assertEqual(response.status_code, 201)

        result = response.data["answers"][0]

        self.assertTrue(result["is_correct"])

        self.assertEqual(
            result["picked_options"][0]["feedback"],
            self.o1.feedback
        )

        self.assertEqual(
            result["correct_option_ids"],
            [self.o1.id]
        )

        self.assertEqual(Attempt.objects.count(), 1)
        self.assertEqual(AttemptAnswer.objects.count(), 2)

        saved_answer = AttemptAnswer.objects.get(
            question=self.q1
        )

        self.assertEqual(
            list(saved_answer.picked_options.all()),
            [self.o1]
        )

    def test_attempt_transaction_rollback(self):
        with patch(
            "quizzes.services.AttemptAnswer.objects.create",
            side_effect=RuntimeError("Simulated database error")
        ):
            with self.assertRaises(RuntimeError):
                self.submit()

        self.assertEqual(Attempt.objects.count(), 0)
        self.assertEqual(AttemptAnswer.objects.count(), 0)

        self.assertFalse(
            get_user_model().objects.filter(
                username="TestLearner"
            ).exists()
        )

    # Step 5: Retakes and attempt history tests

    def test_retakes_preserve_best_score_and_pass(self):
        first_response = self.submit()
        self.assertEqual(first_response.status_code, 201)

        self.payload["answers"][0]["option_id"] = self.o2.id
        self.payload["answers"][1]["option_ids"] = [self.o5.id]

        second_response = self.submit()

        self.assertEqual(second_response.status_code, 201)
        self.assertEqual(second_response.data["score"], 0)
        self.assertFalse(second_response.data["passed"])

        response = self.client.get(
            self.attempt_url,
            {"learner": "TestLearner"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_attempts"], 2)
        self.assertEqual(response.data["best_score"], 2)
        self.assertTrue(response.data["passed"])

        self.assertEqual(
            response.data["attempts"][0]["score"], 0
        )

    def test_history_filters_by_learner(self):
        first_response = self.submit()
        self.assertEqual(first_response.status_code, 201)

        self.payload["learner"] = "AnotherLearner"

        second_response = self.submit()
        self.assertEqual(second_response.status_code, 201)

        response = self.client.get(
            self.attempt_url,
            {"learner": "TestLearner"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_attempts"], 1)

    def test_history_without_attempts(self):
        response = self.client.get(
            self.attempt_url,
            {"learner": "NewLearner"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_attempts"], 0)
        self.assertIsNone(response.data["best_score"])
        self.assertFalse(response.data["passed"])
        self.assertEqual(response.data["attempts"], [])

    def test_history_missing_learner(self):
        response = self.client.get(self.attempt_url)
        self.assertEqual(response.status_code, 400)

