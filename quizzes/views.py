from rest_framework import generics
from .models import Quiz
from .serializers import QuizSerializer


# Handle POST requests to create a new quiz.
class QuizCreateView(generics.CreateAPIView):

    # Specify which database model we are working with.
    queryset = Quiz.objects.all()

    # Specify which serializer handles the data.
    serializer_class = QuizSerializer


# Handle GET requests to retrieve an existing quiz.
class QuizDetailView(generics.RetrieveAPIView):

    # Retrieve the quiz along with its questions and options.
    # Prefetching reduces unnecessary database queries.
    queryset = Quiz.objects.prefetch_related("questions__options")

    serializer_class = QuizSerializer