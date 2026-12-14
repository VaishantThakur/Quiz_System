# Quiz System

A REST API for creating quizzes, submitting answers, scoring attempts and tracking learner performance.

## Technology Stack

- Python
- Django
- Django REST Framework
- SQLite
- Git and GitHub

## Features

- Single-answer and multiple-answer questions.
- Feedback for every answer option.
- Nested quiz creation with validation.
- Separate author and learner views.
- Automatic scoring and pass/fail calculation.
- Unlimited retakes.
- Attempt history and best score tracking.
- Permanent overall passing status after a successful attempt.
- Database transactions to prevent partial saves.

## Setup

Clone the repository:

```bash
git clone https://github.com/VaishantThakur/Quiz_System.git
cd Quiz_System
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Apply database migrations:

```bash
python manage.py migrate
```

Create an administrator account:

```bash
python manage.py createsuperuser
```

Start the development server:

```bash
python manage.py runserver 8001
```

The API is available at http://127.0.0.1:8001.

## Database Models

| Model | Purpose |
|---|---|
| Quiz | Stores the title and optional pass mark. |
| Question | Stores question text, order and answer type. |
| Option | Stores answer options, correctness and feedback. |
| Attempt | Stores learner scores and passing status. |
| AttemptAnswer | Connects submitted answers to selected options. |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /quizzes | Create a quiz. |
| GET | /quizzes/{id} | Retrieve the complete quiz. |
| GET | /quizzes/{id}/take | Retrieve the learner-safe quiz. |
| POST | /quizzes/{id}/attempts | Submit and score an attempt. |
| GET | /quizzes/{id}/attempts?learner=Vaishant | Retrieve attempt history. |

## API Examples

### Create a quiz

```bash
curl -i -X POST "http://127.0.0.1:8001/quizzes" -H "Content-Type: application/json" --data-binary "@sample_quiz.json"
```

### Retrieve the complete quiz

```bash
curl -i "http://127.0.0.1:8001/quizzes/1"
```

### Retrieve the learner view

```bash
curl -i "http://127.0.0.1:8001/quizzes/1/take"
```

### Submit an attempt

```bash
curl -i -X POST "http://127.0.0.1:8001/quizzes/1/attempts" -H "Content-Type: application/json" --data-binary "@sample_attempt.json"
```

### Retrieve attempt history

```bash
curl -i "http://127.0.0.1:8001/quizzes/1/attempts?learner=Vaishant"
```

On Windows PowerShell, use curl.exe instead of curl.

The example IDs correspond to the original two-question
development quiz. Adjust quiz, question and option IDs
to match the records in your local database.

Actual API responses are recorded in [api_examples.md](api_examples.md).

## Validation Rules

- A quiz must contain between 1 and 50 questions.
- Each question must contain between 2 and 10 options.
- Single-answer questions must have exactly one correct option.
- Multiple-answer questions must have at least one correct
  and one incorrect option.
- The pass mark must be between 1 and the number of questions.
- Every question must be answered exactly once.
- Selected options must belong to the corresponding question.
- The submitted answer field must match the question type.
- Duplicate question and option IDs are rejected.
- Invalid submissions must not create partial database records.

## Scoring

Each correctly answered question contributes one point.

For multiple-answer questions, the selected options must
exactly match the set of correct options.

An attempt passes when its score meets or exceeds the
pass mark. If no pass mark is specified, every valid
attempt passes.

A learner's overall passing status remains true after
their first successful attempt.

## Project Structure

- config/ - Django project configuration.
- quizzes/models.py - Database models.
- quizzes/serializers.py - Serialization and validation.
- quizzes/views.py - API request handling.
- quizzes/services.py - Scoring and attempt history logic.
- quizzes/urls.py - API routes.
- quizzes/admin.py - Django administration.
- quizzes/tests.py - Automated API tests.
- sample_quiz.json - Example quiz request.
- sample_attempt.json - Example attempt request.
- api_examples.md - Recorded API responses.

## Automated Testing

Run the test suite:

```bash
python manage.py test quizzes -v 2
```

The test suite covers quiz creation, validation, learner
views, scoring, feedback, invalid submissions, transaction
rollback, retakes and attempt history.

## Current Scope

This project is intended for local development.
Authentication and role-based access control have not
been implemented. Learner identification is based on
the submitted username.

## What I Learned

### Step 1 - Models

[Add personal learning notes.]

### Step 2 - Quiz Creation and Retrieval

[Add personal learning notes.]

### Step 3 - Learner View

[Add personal learning notes.]

### Step 4 - Attempt Submission

[Add personal learning notes.]

### Step 5 - Retakes and History

[Add personal learning notes.]

