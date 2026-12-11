from django.db import models
from django.conf import settings


# Each model represents a table in the database.
# Each field represents a column in that table.


class Quiz(models.Model):

    title = models.CharField(max_length=255)

    # The pass mark is optional.
    # null=True allows NULL values in the database.
    # blank=True allows the field to be left empty.
    pass_mark = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title


class Question(models.Model):

    # Define the two types of questions allowed.
    class AnswerType(models.TextChoices):
        SINGLE = "single", "Single answer"
        MULTIPLE = "multiple", "Multiple answers"

    # ForeignKey connects a question to a quiz.
    # CASCADE deletes the questions if their quiz is deleted.
    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    text = models.TextField()

    order = models.PositiveIntegerField()

    answer_type = models.CharField(
        max_length=8,
        choices=AnswerType.choices
    )

    # Arrange questions according to their order.
    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text


class Option(models.Model):

    # Each option belongs to a question.
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="options"
    )

    text = models.TextField()

    order = models.PositiveIntegerField()

    # BooleanField stores True or False.
    is_correct = models.BooleanField(default=False)

    # Feedback for each individual option.
    feedback = models.TextField()

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text


class Attempt(models.Model):

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="attempts"
    )

    # Use Django's existing user model for the learner.
    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_attempts"
    )

    score = models.PositiveIntegerField(default=0)

    passed = models.BooleanField(default=False)

    # Automatically stores the date and time of creation.
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.learner} - {self.quiz}"


class AttemptAnswer(models.Model):

    attempt = models.ForeignKey(
        Attempt,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="attempt_answers"
    )

    # ManyToManyField allows multiple options to be selected.
    picked_options = models.ManyToManyField(
        Option,
        blank=True,
        related_name="attempt_answers"
    )

    # Prevent duplicate answers to the same question
    # within a single attempt.
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_attempt_question"
            )
        ]

    def __str__(self):
        return f"Attempt {self.attempt_id}: Question {self.question_id}"