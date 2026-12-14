# API Request and Response Examples

## POST /quizzes
HTTP/1.1 201 Created
Date: Mon, 14 Dec 2026 06:22:01 GMT
Server: WSGIServer CPython/3.15.2
Content-Type: application/json
Vary: Accept, Cookie
Allow: POST, OPTIONS
X-Frame-Options: DENY
Content-Length: 337
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin

{"id":3,"title":"Sample Physics Quiz","pass_mark":1,"questions":[{"id":4,"text":"What is the SI unit of force?","order":1,"answer_type":"single","options":[{"id":8,"text":"Newton","order":1,"is_correct":true,"feedback":"Correct unit of force."},{"id":9,"text":"Joule","order":2,"is_correct":false,"feedback":"Joule measures energy."}]}]}

## GET /quizzes/1
HTTP/1.1 200 OK
Date: Mon, 14 Dec 2026 06:22:01 GMT
Server: WSGIServer CPython/3.15.2
Content-Type: application/json
Vary: Accept, Cookie
Allow: GET, HEAD, OPTIONS
X-Frame-Options: DENY
Content-Length: 760
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin

{"id":1,"title":"Basic Physics Quiz","pass_mark":1,"questions":[{"id":1,"text":"What is the SI unit of force?","order":1,"answer_type":"single","options":[{"id":1,"text":"Newton","order":1,"is_correct":true,"feedback":"Correct. Force is measured in newtons."},{"id":2,"text":"Joule","order":2,"is_correct":false,"feedback":"Incorrect. Joule is a unit of energy."}]},{"id":2,"text":"Which quantities are vectors?","order":2,"answer_type":"multiple","options":[{"id":3,"text":"Velocity","order":1,"is_correct":true,"feedback":"Velocity has magnitude and direction."},{"id":4,"text":"Force","order":2,"is_correct":true,"feedback":"Force has magnitude and direction."},{"id":5,"text":"Mass","order":3,"is_correct":false,"feedback":"Mass is a scalar quantity."}]}]}

## GET /quizzes/1/take
HTTP/1.1 200 OK
Date: Mon, 14 Dec 2026 06:22:01 GMT
Server: WSGIServer CPython/3.15.2
Content-Type: application/json
Vary: Accept, Cookie
Allow: GET, HEAD, OPTIONS
X-Frame-Options: DENY
Content-Length: 426
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin

{"id":1,"title":"Basic Physics Quiz","pass_mark":1,"questions":[{"id":1,"text":"What is the SI unit of force?","order":1,"answer_type":"single","options":[{"id":1,"text":"Newton","order":1},{"id":2,"text":"Joule","order":2}]},{"id":2,"text":"Which quantities are vectors?","order":2,"answer_type":"multiple","options":[{"id":3,"text":"Velocity","order":1},{"id":4,"text":"Force","order":2},{"id":5,"text":"Mass","order":3}]}]}

## POST /quizzes/1/attempts
HTTP/1.1 201 Created
Date: Mon, 14 Dec 2026 06:22:01 GMT
Server: WSGIServer CPython/3.15.2
Content-Type: application/json
Vary: Accept, Cookie
Allow: GET, POST, HEAD, OPTIONS
X-Frame-Options: DENY
Content-Length: 691
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin

{"id":4,"quiz_id":1,"learner":"Vaishant","score":2,"passed":true,"created_at":"2026-12-14T06:22:01.345415Z","answers":[{"question_id":1,"text":"What is the SI unit of force?","is_correct":true,"picked_option_ids":[1],"correct_option_ids":[1],"picked_options":[{"id":1,"text":"Newton","is_correct":true,"feedback":"Correct. Force is measured in newtons."}]},{"question_id":2,"text":"Which quantities are vectors?","is_correct":true,"picked_option_ids":[3,4],"correct_option_ids":[3,4],"picked_options":[{"id":3,"text":"Velocity","is_correct":true,"feedback":"Velocity has magnitude and direction."},{"id":4,"text":"Force","is_correct":true,"feedback":"Force has magnitude and direction."}]}]}

## GET Attempt History
HTTP/1.1 200 OK
Date: Mon, 14 Dec 2026 06:22:01 GMT
Server: WSGIServer CPython/3.15.2
Content-Type: application/json
Vary: Accept, Cookie
Allow: GET, POST, HEAD, OPTIONS
X-Frame-Options: DENY
Content-Length: 400
X-Content-Type-Options: nosniff
Referrer-Policy: same-origin
Cross-Origin-Opener-Policy: same-origin

{"quiz_id":1,"learner":"Vaishant","total_attempts":4,"best_score":2,"passed":true,"attempts":[{"id":4,"score":2,"passed":true,"created_at":"2026-12-14T06:22:01.345415Z"},{"id":3,"score":2,"passed":true,"created_at":"2026-12-14T06:18:24.674175Z"},{"id":2,"score":0,"passed":false,"created_at":"2026-12-14T06:08:31.271197Z"},{"id":1,"score":2,"passed":true,"created_at":"2026-12-14T06:04:28.177642Z"}]}
