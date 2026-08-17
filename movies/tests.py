from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Movie, Prediction

User = get_user_model()

class MovieModelTests(TestCase):
    def test_movie_creation(self):
        movie = Movie.objects.create(
            name="Test Movie",
            release_date="2025-01-01",
            genre="Action",
            director="Jane Doe"
        )
        self.assertEqual(str(movie), "Test Movie")

class MovieViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.movie = Movie.objects.create(
            name="Test Movie",
            release_date="2025-01-01"
        )
        self.client.login(username="testuser", password="password")

    def test_index_view(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

    def test_movie_list_view(self):
        response = self.client.get(reverse('movie_list'))
        self.assertEqual(response.status_code, 200)

    def test_movie_detail_view(self):
        response = self.client.get(reverse('movie_detail', args=[self.movie.pk]))
        self.assertEqual(response.status_code, 200)

    def test_movie_form_view(self):
        response = self.client.get(reverse('movie_form'))
        self.assertEqual(response.status_code, 200)
        response = self.client.post(reverse('movie_form'), {
            'name': 'Another Movie',
            'release_date': '2025-02-02'
        })
        # Should redirect to result if successful
        self.assertEqual(response.status_code, 302)