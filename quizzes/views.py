from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Quiz
from .serializers import (
    QuizSerializer,
    LearnerQuizSerializer,
    AttemptSubmissionSerializer,
    AttemptResultSerializer,
    AttemptHistorySerializer
)
from .services import submit_attempt, get_attempt_history


class QuizCreateView(generics.CreateAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer


class QuizDetailView(generics.RetrieveAPIView):
    queryset = Quiz.objects.prefetch_related("questions__options")
    serializer_class = QuizSerializer


class LearnerQuizView(generics.RetrieveAPIView):
    queryset = Quiz.objects.prefetch_related("questions__options")
    serializer_class = LearnerQuizSerializer


class QuizAttemptView(APIView):

    # Submit and score a new attempt.
    def post(self, request, pk):
        quiz = get_object_or_404(Quiz, pk=pk)

        serializer = AttemptSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = submit_attempt(quiz, serializer.validated_data)
        result_serializer = AttemptResultSerializer(result)

        return Response(
            result_serializer.data,
            status=status.HTTP_201_CREATED
        )

    # Retrieve previous attempts for a specific learner.
    def get(self, request, pk):
        quiz = get_object_or_404(Quiz, pk=pk)

        learner_name = request.query_params.get("learner")

        # A learner name must be supplied.
        if not learner_name or not learner_name.strip():
            raise ValidationError({
                "learner": "A learner name is required."
            })

        # Apply the same username validation used during submission.
        learner_field = AttemptSubmissionSerializer().fields["learner"]
        learner_name = learner_field.run_validation(learner_name)

        history = get_attempt_history(quiz, learner_name)
        serializer = AttemptHistorySerializer(history)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
