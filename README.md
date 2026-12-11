# Quiz System

A backend quiz management system built using Python, Django, Django REST Framework (DRF) and SQLite.

## Features

- Single-answer and multiple-answer questions.
- Individual feedback for every option.
- Optional pass mark.
- Nested quiz creation and retrieval.
- Input validation.
- Atomic database transactions.
- Django administration interface.

## Database Models

- Quiz
- Question
- Option
- Attempt
- AttemptAnswer

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /quizzes | Create a quiz with questions and options |
| GET | /quizzes/{id} | Retrieve a complete quiz |

## Validation

- Minimum 1 and maximum 50 questions per quiz.
- Minimum 2 and maximum 10 options per question.
- Single-answer questions must have exactly one correct option.
- Multiple-answer questions must have at least one correct and one incorrect option.
- Pass mark must be between 1 and the total number of questions, if provided.
- Invalid requests must not create partial database records.

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Automated Testing

```bash
python manage.py test quizzes -v 2
```

The test suite includes 21 tests covering creation, retrieval, validation, missing fields and transaction rollback.

## Current Scope

Quiz creation and retrieval are implemented. The Attempt and AttemptAnswer models provide the foundation for future learner submissions and scoring.
