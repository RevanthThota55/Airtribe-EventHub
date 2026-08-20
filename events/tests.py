from datetime import date

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Event


class EventHubApiTests(APITestCase):
    def setUp(self):
        self.event = Event.objects.create(
            title='Django Meetup',
            venue='Bangalore',
            date=date(2026, 9, 20),
            total_seats=3,
            available_seats=3,
            status='upcoming'
        )

    def test_event_filters(self):
        response = self.client.get('/api/events/?status=upcoming&venue=bang')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.event.id)

    def test_reservation_deducts_and_cancellation_restores_seats(self):
        response = self.client.post('/api/reservations/', {
            'event': self.event.id,
            'attendee_name': 'Priya Sharma',
            'attendee_email': 'priya@example.com',
            'seats_reserved': 2
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 1)

        cancel_response = self.client.post(f'/api/reservations/{response.data["id"]}/cancel/')

        self.assertEqual(cancel_response.status_code, status.HTTP_200_OK)
        self.assertEqual(cancel_response.data['status'], 'cancelled')
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 3)

    def test_overbooking_returns_bad_request(self):
        response = self.client.post('/api/reservations/', {
            'event': self.event.id,
            'attendee_name': 'Priya Sharma',
            'attendee_email': 'priya@example.com',
            'seats_reserved': 4
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Only 3 seat(s) available.', str(response.data))
