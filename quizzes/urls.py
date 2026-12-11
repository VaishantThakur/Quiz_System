from django.urls import path
from .views import QuizCreateView, QuizDetailView


urlpatterns = [

    # Endpoint for creating a quiz.
    path("quizzes", QuizCreateView.as_view(), name="quiz-create"),

    # Endpoint for retrieving a quiz using its ID.
    path("quizzes/<int:pk>", QuizDetailView.as_view(), name="quiz-detail"),

]