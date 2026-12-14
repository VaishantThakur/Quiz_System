from django.urls import path
from .views import QuizCreateView, QuizDetailView, LearnerQuizView, QuizAttemptView

urlpatterns = [
    path("quizzes", QuizCreateView.as_view(), name="quiz-create"),
    path("quizzes/<int:pk>", QuizDetailView.as_view(), name="quiz-detail"),
    path("quizzes/<int:pk>/take", LearnerQuizView.as_view(), name="quiz-take"),
    path("quizzes/<int:pk>/attempts", QuizAttemptView.as_view(), name="quiz-attempts"),
]
