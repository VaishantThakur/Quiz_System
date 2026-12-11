from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    # Django's built-in administration interface.
    path("admin/", admin.site.urls),

    # Include the URLs defined in our quizzes application.
    path("", include("quizzes.urls")),

]