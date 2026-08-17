from django.db import models
from django.conf import settings

class Movie(models.Model):
    name = models.CharField(max_length=150)
    release_date = models.DateField()
    genre = models.CharField(max_length=70, blank=True, null=True)
    director = models.CharField(max_length=100, blank=True, null=True)
    cast = models.CharField(max_length=200, blank=True, null=True)
    budget = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    poster = models.ImageField(upload_to='movie_posters/', blank=True, null=True)

    def __str__(self):
        return self.name

class Prediction(models.Model):
    STATUS_CHOICES = (
        ('Success', 'Success (Hit)'),
        ('Flop', 'Flop'),
    )
    movie = models.OneToOneField(Movie, on_delete=models.CASCADE, related_name='prediction')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='predictions')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    probability = models.FloatField(default=0.0)
    date_predicted = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.movie.name} — {self.status} ({self.probability:.2f}%)'