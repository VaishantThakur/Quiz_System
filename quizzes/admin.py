from django.contrib import admin

# Import the five models from our models.py file.
from .models import Quiz, Question, Option, Attempt, AttemptAnswer


# Register the Quiz model with the admin interface.
@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):

    # Define which columns are displayed.
    list_display = ("id", "title", "pass_mark")

    search_fields = ("title",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):

    list_display = ("id", "quiz", "text", "order", "answer_type")

    list_filter = ("answer_type", "quiz")


@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):

    list_display = ("id", "question", "text", "order", "is_correct")

    list_filter = ("is_correct",)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):

    list_display = ("id", "quiz", "learner", "score", "passed", "created_at")


@admin.register(AttemptAnswer)
class AttemptAnswerAdmin(admin.ModelAdmin):

    list_display = ("id", "attempt", "question")

    # Provides an interface for selecting multiple options.
    filter_horizontal = ("picked_options",)