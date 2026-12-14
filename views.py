from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Quiz
from .serializers import (
    QuizSerializer,
    LearnerQuizSerializer,
    AttemptSubmissionSerializer,
    AttemptResultSerializer
)
from .services import submit_attempt


# Step 2: Create a new quiz using a POST request
class QuizCreateView(generics.CreateAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer


# Step 2: Retrieve a complete quiz using a GET request
# Includes correct answers and feedback
class QuizDetailView(generics.RetrieveAPIView):
    queryset = Quiz.objects.prefetch_related("questions__options")
    serializer_class = QuizSerializer


# Step 3: Retrieve the learner-facing version of the quiz
# Correct answers and feedback are excluded by the serializer
class LearnerQuizView(generics.RetrieveAPIView):
    queryset = Quiz.objects.prefetch_related("questions__options")
    serializer_class = LearnerQuizSerializer


# Step 4: Handle quiz attempt submissions
class QuizAttemptView(APIView):

    def post(self, request, pk):

        # Retrieve the quiz using its primary key
        # Return HTTP 404 if the quiz does not exist
        quiz = get_object_or_404(Quiz, pk=pk)

        # request.data contains the submitted request body
        serializer = AttemptSubmissionSerializer(
            data=request.data
        )

        # Return HTTP 400 if the submitted data is invalid
        serializer.is_valid(raise_exception=True)

        # Call the service responsible for validation,
        # scoring, feedback and database storage
        result = submit_attempt(
            quiz,
            serializer.validated_data
        )

        # Convert the result into a structured API response
        result_serializer = AttemptResultSerializer(result)

        # HTTP 201 indicates that an attempt was created
        return Response(
            result_serializer.data,
            status=status.HTTP_201_CREATED
        )