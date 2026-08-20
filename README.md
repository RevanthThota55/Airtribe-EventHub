# EventHub API

EventHub is a Django REST Framework backend for browsing events, reserving seats, and cancelling reservations.

## How to run

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/api/`.

## Endpoints

| Method | Endpoint | What it does |
| --- | --- | --- |
| GET | `/api/events/` | Lists all events. |
| POST | `/api/events/` | Creates an event. |
| GET | `/api/events/{id}/` | Gets one event. |
| PUT/PATCH | `/api/events/{id}/` | Updates an event. |
| DELETE | `/api/events/{id}/` | Deletes an event and its reservations. |
| GET | `/api/events/?status=upcoming` | Filters events by status. |
| GET | `/api/events/?venue=bangalore` | Filters events by venue name. |
| GET | `/api/reservations/` | Lists all reservations. |
| POST | `/api/reservations/` | Creates a confirmed reservation and deducts seats. |
| GET | `/api/reservations/{id}/` | Gets one reservation. |
| GET | `/api/reservations/?event_id=1` | Lists reservations for one event. |
| POST | `/api/reservations/{id}/cancel/` | Cancels a reservation and restores its seats. |

## Sample requests

Create an event:

```json
{
  "title": "PyCon India 2026",
  "venue": "NIMHANS Convention Centre, Bangalore",
  "date": "2026-09-20",
  "total_seats": 500,
  "available_seats": 500,
  "status": "upcoming"
}
```

Create a reservation:

```json
{
  "event": 1,
  "attendee_name": "Priya Sharma",
  "attendee_email": "priya@example.com",
  "seats_reserved": 2
}
```

## Design decision

The reservation serializer changes `available_seats` while creating the reservation so the two related updates are kept together. It also locks the event row inside a transaction, which avoids two requests reserving the same final seats at the same time.

## Postman screenshots

Successful reservation (`201 Created`):

![Successful reservation](screenshots/reservation-success.png)

Overbooking failure (`400 Bad Request`):

![Overbooking failure](screenshots/overbooking-failure.png)

Successful cancellation (`200 OK`):

![Successful cancellation](screenshots/cancellation-success.png)
