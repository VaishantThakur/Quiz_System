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